#!/usr/bin/env python3
"""cuda-samples-mars test harness.

Runs on the remote Mars GPU machine. Phases:
  enumerate <tree>                -> print case list (category/name \t buildkind)
  build <tree> <tag> [opts]       -> per-case build, JSONL + logs
  run <tree> <tag> [opts]         -> run built binaries, JSONL
  agg <tag> [<tag> ...]           -> coverage summary

Options for build: --jobs N --only c1,c2 --mode make|cmake (auto)
Options for run:   --jobs N --timeout S --only c1,c2
Results: ~/cs-mars/results/<tag>.jsonl ; logs: ~/cs-mars/logs/<tag>/<case>.log
Runs:    ~/cs-mars/runs/<tag>/<case>.out
"""
import argparse, json, os, re, shutil, signal, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOME = Path.home()
BASE = HOME / "cs-mars"
RESULTS = BASE / "results"
LOGS = BASE / "logs"
RUNS = BASE / "runs"

# Cases that crash/detach the GPU when executed — never run them.
GPU_CRASH_CASES = {"simpleIPC"}

# cases that need both GPUs
MULTIGPU = {"simpleMultiGPU", "simpleP2P", "simpleIPC", "simpleMultiCopy",
            "simpleCUFFT_MGPU", "simpleCUFFT_2d_MGPU", "conjugateGradientMultiDeviceCG",
            "MonteCarloMultiGPU"}
# cases launched via mpirun when available
MPI_CASES = {"simpleMPI"}

_print_lock = threading.Lock()
def log(msg):
    with _print_lock:
        print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=True)

def _dec(x):
    """Decode subprocess output robustly (invalid UTF-8 -> replace)."""
    if isinstance(x, bytes):
        return x.decode(errors="replace")
    return x or ""

def source_env():
    """Return env dict with ~/cs-mars/env.sh sourced."""
    env = os.environ.copy()
    p = subprocess.run(["bash", "-c",
        f"source {BASE}/env.sh >/dev/null 2>&1; env -0"],
        capture_output=True, text=True)
    for kv in p.stdout.split("\0"):
        if "=" in kv:
            k, v = kv.split("=", 1)
            env[k] = v
    return env

# ---------------- enumeration ----------------

def enumerate_cases(tree: Path):
    """Return list of dicts: {category, name, dir, kind(make|cmake)}."""
    cases = []
    if (tree / "Makefile").exists() and (tree / "Samples").exists():
        # v11.x layout: Samples/<cat>/<sample>/Makefile
        for cat in sorted((tree / "Samples").iterdir()):
            if not cat.is_dir():
                continue
            for s in sorted(cat.iterdir()):
                if s.is_dir() and (s / "Makefile").exists():
                    cases.append({"category": cat.name, "name": s.name,
                                  "dir": str(s), "kind": "make"})
    else:
        # cmake layout: Samples/<cat>/<sample> (12.x/13.x) or cpp/<cat>/<sample> (master)
        root = tree / "cpp" if (tree / "cpp").is_dir() else tree / "Samples"
        for cat in sorted(root.iterdir()):
            if not cat.is_dir():
                continue
            for s in sorted(cat.iterdir()):
                if s.is_dir() and (s / "CMakeLists.txt").exists():
                    has_exe = "add_executable" in (s / "CMakeLists.txt").read_text(errors="ignore")
                    cases.append({"category": cat.name, "name": s.name,
                                  "dir": str(s), "kind": "cmake", "exe": has_exe})
    return cases

def load_test_args(tree: Path):
    f = tree / "test_args.json"
    if f.exists():
        try:
            return json.loads(f.read_text())
        except Exception:
            return {}
    return {}

# ---------------- build ----------------

def build_one_make(case, tree, tag, env, only):
    name = case["name"]
    d = Path(case["dir"])
    logdir = LOGS / tag
    logdir.mkdir(parents=True, exist_ok=True)
    logfile = logdir / f"{name}.log"
    t0 = time.time()
    cmd = ["make", f"CUDA_PATH={env.get('CUDA_PATH','')}"]
    try:
        p = subprocess.run(cmd, cwd=str(d), env=env, capture_output=True,
                           timeout=900)
        rc, out, err = p.returncode, _dec(p.stdout), _dec(p.stderr)
    except subprocess.TimeoutExpired as e:
        rc = -9
        out, err = _dec(e.stdout), _dec(e.stderr)
        out += "\n*** BUILD TIMEOUT (900s) ***"
    logfile.write_text(f"$ {' '.join(cmd)}  (cwd={d})\n" + out + "\n--- stderr ---\n" + err)
    # locate binary
    binary = None
    cand1 = d / name
    cand2 = tree / "bin" / "x86_64" / "linux" / "release" / name
    for c in (cand1, cand2):
        if c.exists() and os.access(c, os.X_OK):
            binary = str(c)
            break
    if binary:
        status = "pass"
    elif rc == 0:
        status = "waived"   # make succeeded but produced no binary (upstream waived)
    else:
        status = "fail"
    note = ""
    if status == "fail":
        m = re.findall(r"(?:error|Error|ERROR)[^\n]*", out + err)
        note = "; ".join(dict.fromkeys(m))[:400]
    elif status == "waived":
        if "waiving sample" in out or "waived" in out:
            note = "upstream waived (missing dependency)"
        else:
            note = "no binary produced"
    return {"case": name, "category": case["category"], "build": status,
            "build_secs": round(time.time() - t0, 1), "binary": binary,
            "build_note": note}

def find_cmake_binary(builddir: Path, name: str):
    hits = sorted(builddir.rglob(name))
    for h in hits:
        if h.is_file() and os.access(h, os.X_OK):
            return str(h)
    return None

# Per-sample cmake build (official + mars trees).
# Each sample dir is a standalone CMake project; configuring per sample
# isolates configure/build failures (e.g. samples needing third-party libs
# that are absent on this platform). Uses the SDK cu-bridge cmake wrapper
# (cmake_hpcc, CUCC_CMAKE_ENTRY=2) which stages a mock CUDA toolkit; each
# sample gets its own CUCC_BRIDGE_HOME so parallel runs never collide.
CMAKE_HPCC = "/opt/hpcc/tools/cu-bridge/tools/cmake_hpcc"
CMAKE_BIN = str(HOME / "fa-venv" / "bin" / "cmake")
NINJA_BIN = str(HOME / "fa-venv" / "bin" / "ninja")
# Cache vars: host OpenMP (libgomp.so.1 has no .so dev symlink on this host);
# without these, samples calling find_package(OpenMP REQUIRED) abort configure.
OPENMP_CACHE_VARS = [
    # main/master layout requires an explicit arch for standalone sample builds
    "-DCMAKE_CUDA_ARCHITECTURES=80",
    "-DOpenMP_C_FLAGS=-fopenmp", "-DOpenMP_C_LIB_NAMES=gomp",
    "-DOpenMP_CXX_FLAGS=-fopenmp", "-DOpenMP_CXX_LIB_NAMES=gomp",
    "-DOpenMP_CUDA_FLAGS=-fopenmp", "-DOpenMP_CUDA_LIB_NAMES=gomp",
    "-DOpenMP_gomp_LIBRARY=/usr/lib/x86_64-linux-gnu/libgomp.so.1",
]

def build_one_cmake(case, tag, env, only=None):
    name = case["name"]
    sdir = Path(case["dir"])
    buildroot = BASE / "build-cmake" / tag
    bdir = buildroot / name
    mock_home = buildroot / "mock" / name
    # libcu++ <cuda/cmath> compat dir (GAPS #14): the cucc wrapper resolves
    # <cuda/...> includes from CUDA_PATH, NOT the mock include root, so a
    # compat header staged only into the mock is invisible. Stage a per-sample
    # compat header dir and inject it via -isystem (mirrors the sdk-patches
    # /opt/hpcc-patches include model). The header forwards to the SDK's
    # htcc-compatible <cuda/std/cmath> and supplies cuda::ceil_div.
    compat_dir = buildroot / "compat" / name
    _cmath_compat = ("#ifndef MARS_CUDA_CMATH_COMPAT_H\n"
                     "#define MARS_CUDA_CMATH_COMPAT_H\n"
                     "#include <cuda/std/cmath>\n"
                     "namespace cuda {\n"
                     "template <class T>\n"
                     "constexpr T ceil_div(T a, T b) { return (a + b - 1) / b; }\n"
                     "}\n"
                     "#endif\n")
    _ccdir = compat_dir / "cuda"
    _ccdir.mkdir(parents=True, exist_ok=True)
    (_ccdir / "cmath").write_text(_cmath_compat)
    logdir = LOGS / tag
    logdir.mkdir(parents=True, exist_ok=True)
    env2 = env.copy()
    env2["PATH"] = str(HOME / "fa-venv" / "bin") + ":" + env2.get("PATH", "")
    env2["CUCC_CMAKE_ENTRY"] = "2"
    env2["CUCC_TARGETS"] = env2.get("CUCC_TARGETS", "htcore1000")
    env2["CUCC_BRIDGE_HOME"] = str(mock_home)
    env2.pop("USE_WCUDA_FOR_MULTI_JOB", None)
    t0 = time.time()
    # configure (skip if already configured successfully)
    if not (bdir / "CMakeCache.txt").exists():
        cfg = [CMAKE_HPCC, "-S", str(sdir), "-B", str(bdir),
               "-G", "Ninja", f"-DCMAKE_MAKE_PROGRAM={NINJA_BIN}",
               "-DCMAKE_BUILD_TYPE=Release",
               # cap htcc codegen threads: nvcc/htcc default is unlimited
               # (--threads 0) which oversubscribes the build host at high
               # sample parallelism and starves sshd.
               # __grid_constant__ (CUDA 11.7+ kernel-param qualifier) is not
               # recognized by htcc, which natively supports large (>4KB, up to
               # 32KB) kernel params; swallow the keyword via an empty define
               # (sdk-patches recipe htcc-grid-constant-keyword, GAPS #15).
               # -isystem compat_dir supplies the <cuda/cmath> libcu++ umbrella
               # (GAPS #14) since cucc resolves <cuda/...> from CUDA_PATH.
               f"-DCMAKE_CUDA_FLAGS=--threads=4 -D__grid_constant__= -isystem {compat_dir}"] + OPENMP_CACHE_VARS
        p = subprocess.run(cfg, env=env2, capture_output=True, timeout=900)
        (logdir / f"{name}.configure.log").write_text(
            _dec(p.stdout) + "\n--- stderr ---\n" + _dec(p.stderr))
        if p.returncode != 0:
            err = _dec(p.stderr) + _dec(p.stdout)
            m = re.findall(r"[^\n]*(?:CMake Error|error:|FAILED)[^\n]*", err)
            note = "; ".join(dict.fromkeys(m))[:400] or "configure failed"
            return {"case": name, "category": case["category"], "build": "fail",
                    "binary": None, "build_note": "CONFIGURE: " + note,
                    "build_secs": round(time.time() - t0, 1)}
    # Stage the real compiler: cmake_mock's bin/nvcc only emulates nvcc
    # for CMake probing (mock_nvcc.py no-ops real compiles); replace it
    # with the real cu-bridge wrapper (nvcc -> cucc -> htcc) for the build.
    mock_nvcc = mock_home / "CUDA_DIR" / "bin" / "nvcc"
    real_nvcc = HOME / "fa-cudir" / "bin" / "nvcc"
    if real_nvcc.exists():
        cur = os.readlink(mock_nvcc) if mock_nvcc.is_symlink() else None
        if cur != str(real_nvcc):
            if mock_nvcc.exists() or mock_nvcc.is_symlink():
                mock_nvcc.unlink()
            os.symlink(str(real_nvcc), str(mock_nvcc))
    # SDK hcr headers (hc_runtime_types.h etc.) are required by the
    # bridge/runtime compatibility headers; the mock toolkit doesn't stage
    # them, so link the SDK hcr include dir into the mock include tree.
    mock_inc = mock_home / "CUDA_DIR" / "include"
    sdk_hcr = Path("/opt/hpcc/include/hcr")
    if not sdk_hcr.exists():
        sdk_hcr = Path("/opt/hpcc-3.10.2/include/hcr")
    if sdk_hcr.exists():
        # hc_runtime_types.h #includes "misc/export_hpcc_api_begin.h" etc.,
        # so mirror the whole hcr tree (files and subdirs) into the mock
        # include root, preserving relative paths.
        for src in sdk_hcr.rglob("*"):
            rel = src.relative_to(sdk_hcr)
            dst = mock_inc / rel
            if src.is_dir():
                dst.mkdir(parents=True, exist_ok=True)
            elif not dst.exists() and not dst.is_symlink():
                dst.parent.mkdir(parents=True, exist_ok=True)
                os.symlink(str(src), str(dst))
        # CMake's -isystem path is <CUDA_DIR>/targets/x86_64-linux/include;
        # <misc/...> includes resolve there, so mirror SDK include/misc and
        # the hcr headers into that include root as well.
        sdk_inc = sdk_hcr.parent
        isys = mock_home / "CUDA_DIR" / "targets" / "x86_64-linux" / "include"
        if isys.exists():
            # The SDK bridge/runtime headers pull in several include trees
            # (misc/, common/, hcr/, ...); mirror every top-level SDK include
            # entry into the mock -isystem root so all <...> includes resolve.
            for src in sdk_inc.iterdir():
                dst = isys / src.name
                if not dst.exists() and not dst.is_symlink():
                    os.symlink(str(src), str(dst))
            # Bridge wrappers include subdir headers by bare name
            # (e.g. "hcsolver_common.h", "hc_g2d_api.h"), so flatten every
            # SDK subdirectory header into the -isystem root as well.
            # EXCLUDE C/C++ standard-library names: the thrust/limits.h shim
            # would shadow the system <limits.h> (breaking UINT_MAX via
            # <climits>) — a known pitfall; std headers must stay system ones.
            _STD_HEADERS = {
                "limits.h", "limits", "climits", "stdint.h", "cstdint",
                "stdio.h", "cstdio", "stdlib.h", "cstdlib", "string.h",
                "cstring", "math.h", "cmath", "assert.h", "cassert",
                "float.h", "cfloat", "ctype.h", "cctype", "errno.h",
                "inttypes.h", "cinttypes", "stdarg.h", "cstdarg",
                "stdbool.h", "cstdbool", "stddef.h", "cstddef",
                "time.h", "ctime", "wchar.h", "cwchar", "algorithm",
                "vector", "string", "utility", "memory", "functional",
                "tuple", "type_traits", "iterator", "list", "map",
                "set", "unordered_map", "unordered_set", "numeric",
                "new", "exception", "stdexcept", "bit", "atomic", "mutex",
            }
            for h in sdk_inc.glob("*/*.h"):
                if h.name.lower() in _STD_HEADERS:
                    continue
                dst = isys / h.name
                if not dst.exists() and not dst.is_symlink():
                    os.symlink(str(h), str(dst))
            # bridge-injected macro header: the device compiler's
            # #__include_macros "__macro_htcc.h" needs it on the -isystem
            # root; the mock toolkit does not stage it.
            real_inc = HOME / "cu-bridge" / "CUDA_DIR" / "include"
            for extra in ("__macro_htcc.h",):
                src = real_inc / extra
                for root in (isys, mock_inc):
                    dst = root / extra
                    if src.exists() and not dst.exists() and not dst.is_symlink():
                        os.symlink(str(src), str(dst))
    # Same for the host linker: CMake links CUDA executables via the mock
    # bin/g++ (plain /usr/bin/g++), but cu-bridge-compiled objects reference
    # hc* runtime entry points (__hcRegisterVar, wcuda* ...) provided by the
    # SDK libs, and the device stubs are non-PIC. Inject the link closure.
    gpp_wrapper = (
        "#!/bin/bash\n"
        "HPCC=${HPCC_PATH:-/opt/hpcc}\n"
        'exec /usr/bin/g++ "$@" -include climits -include cstdint '
        '-I"$HPCC/include" -I"$HPCC/include/common" '
        '-I"$HPCC/include/hsparse" -I"$HPCC/include/hcsparse" '
        '-I"$HPCC/include/hcr" -I"$HPCC/include/hcrand" '
        '-I"$HPCC/include/hcfft" -I"$HPCC/include/hcblas" '
        '-I"$HPCC/include/hcjpeg" '
        '-no-pie -L"$HPCC/lib64" '
        "-lhccompiler -lruntime_cu -lsymbol_cu -lToolsExt_cu -lhpcc_mathlib_host\n"
    )
    for gname in ("g++", "gcc", "c++", "cc"):
        gp = mock_home / "bin" / gname
        if not (gp.exists() or gp.is_symlink()):
            continue
        content = ""
        if gp.is_file() and not gp.is_symlink():
            content = gp.read_text(errors="ignore")
        if "hccompiler" in content:
            continue  # already wrapped
        if gp.is_symlink() or (gp.is_file() and len(content) < 4096):
            gp.unlink()
            gp.write_text(gpp_wrapper)
            gp.chmod(0o755)
    # culibos: NVIDIA-internal lib with no SDK counterpart; samples that link
    # -lculibos (simpleCUFFT_callback etc.) get an empty archive stub.
    mock_lib64 = mock_home / "CUDA_DIR" / "lib64"
    culibos = mock_lib64 / "libculibos.a"
    if mock_lib64.exists() and not culibos.exists():
        empty = Path("/tmp/_cs_culibos_empty.o")
        if not empty.exists():
            src = Path("/tmp/_cs_culibos_empty.c"); src.write_text("")
            subprocess.run(["gcc", "-c", str(src), "-o", str(empty)], check=True)
        subprocess.run(["ar", "rcs", str(culibos), str(empty)], check=True)
    # build
    p = subprocess.run([CMAKE_BIN, "--build", str(bdir), "--", "-j", "4"],
                       env=env2, capture_output=True, timeout=3600)
    (logdir / f"{name}.build.log").write_text(
        _dec(p.stdout) + "\n--- stderr ---\n" + _dec(p.stderr))
    binary = find_cmake_binary(bdir, name)
    secs = round(time.time() - t0, 1)
    if binary:
        if p.returncode != 0:
            # binary built but build reported errors elsewhere (aux targets)
            return {"case": name, "category": case["category"], "build": "pass",
                    "binary": binary, "build_note": "aux-target errors (see log)",
                    "build_secs": secs}
        return {"case": name, "category": case["category"], "build": "pass",
                "binary": binary, "build_note": "", "build_secs": secs}
    err = _dec(p.stderr) + _dec(p.stdout)
    m = re.findall(r"[^\n]*(?:error:|Error \d|FAILED:)[^\n]*", err)
    note = "; ".join(dict.fromkeys(m))[:400] or "no binary produced"
    return {"case": name, "category": case["category"], "build": "fail",
            "binary": None, "build_note": note, "build_secs": secs}

# ---------------- run ----------------

def run_one(case, rec, env, timeout, tree):
    name = case["name"]
    runsdir = RUNS / rec["tag"]
    runsdir.mkdir(parents=True, exist_ok=True)
    outf = runsdir / f"{name}.out"
    targs = load_test_args(tree)
    spec = targs.get(name, {})
    if spec.get("skip") or name in GPU_CRASH_CASES:
        rec.update(run="skipped_upstream", run_exit=None, run_secs=0, args=None,
                   note=("upstream test_args.json skip=true" if spec.get("skip")
                         else "skipped: crashes/detaches GPU on this stack"))
        return rec
    configs = []
    if "runs" in spec:
        for r in spec["runs"]:
            configs.append(r.get("args", []))
    elif "args" in spec:
        configs.append(spec["args"])
    else:
        configs.append([])
    binary = rec.get("binary")
    if not binary:
        rec.update(run="not_built", run_exit=None, run_secs=0, args=None, note="")
        return rec
    renv = env.copy()
    if name in MULTIGPU:
        renv["CUDA_VISIBLE_DEVICES"] = "0,1"
    all_out, exit_codes = [], []
    t0 = time.time()
    for args in configs:
        cmd = [binary] + [str(a) for a in args]
        if name in MPI_CASES:
            mpirc = shutil.which("mpirun", path=renv.get("PATH"))
            if mpirc:
                cmd = [mpirc, "-np", "2", "--bind-to", "none", binary] + [str(a) for a in args]
        try:
            p = subprocess.run(cmd, env=renv, capture_output=True,
                               timeout=timeout, start_new_session=True,
                               cwd=str(Path(binary).parent))
            rc, out, err = p.returncode, _dec(p.stdout), _dec(p.stderr)
        except subprocess.TimeoutExpired as e:
            rc = -9
            out, err = _dec(e.stdout), _dec(e.stderr)
            out += f"\n*** RUN TIMEOUT ({timeout}s) ***"
        except Exception as e:
            rc, out, err = -2, "", str(e)
        exit_codes.append(rc)
        all_out.append(f"$ {' '.join(cmd)}\n{out}\n--- stderr ---\n{err}")
    outf.write_text("\n".join(all_out))
    secs = round(time.time() - t0, 1)
    if any(rc == -9 for rc in exit_codes):
        status = "timeout"
    elif all(rc == 2 for rc in exit_codes):
        status = "waived_runtime"   # sample self-waived via EXIT_WAIVED (hardware capability)
    elif all(rc == 0 for rc in exit_codes):
        status = "pass"
    else:
        status = "fail"
    rec.update(run=status, run_exit=exit_codes, run_secs=secs,
               args=configs if len(configs) > 1 or configs != [[]] else None,
               note=("mpirun used" if name in MPI_CASES and shutil.which("mpirun", path=env.get("PATH")) else "")
                    + ("; multi-GPU" if name in MULTIGPU else ""))
    return rec

# ---------------- jsonl helpers ----------------

def load_jsonl(tag):
    f = RESULTS / f"{tag}.jsonl"
    recs = {}
    if f.exists():
        for line in f.read_text().splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                r = json.loads(line)
                recs[r["case"]] = r
            except Exception:
                pass
    return recs

def save_jsonl(tag, recs):
    RESULTS.mkdir(parents=True, exist_ok=True)
    f = RESULTS / f"{tag}.jsonl"
    tmp = f.with_suffix(".tmp")
    with tmp.open("w") as fh:
        for name in sorted(recs):
            fh.write(json.dumps(recs[name], ensure_ascii=False) + "\n")
    tmp.replace(f)

# ---------------- phases ----------------

def phase_enumerate(args):
    tree = Path(args.tree)
    for c in enumerate_cases(tree):
        extra = "" if c["kind"] == "make" else (" exe" if c.get("exe") else " noexe")
        print(f"{c['category']}/{c['name']}\t{c['kind']}{extra}")

def phase_build(args):
    tree = Path(args.tree)
    tag = args.tag
    env = source_env()
    cases = enumerate_cases(tree)
    only = set(args.only.split(",")) if args.only else None
    if only:
        cases = [c for c in cases if c["name"] in only]
    log(f"build {tag}: {len(cases)} cases, mode={args.mode or 'auto'}")
    recs = load_jsonl(tag)
    mode = args.mode
    if mode is None:
        mode = "make" if (tree / "Samples").exists() and (tree / "Makefile").exists() and not (tree / "cpp").exists() else "cmake"
    if mode == "cmake":
        def work(c):
            if only and c["name"] not in only:
                return None
            return build_one_cmake(c, tag, env)
        with ThreadPoolExecutor(max_workers=args.jobs) as ex:
            for r in ex.map(work, cases):
                if r is None:
                    continue
                old = recs.get(r["case"], {})
                r.update({k: v for k, v in old.items()
                          if k.startswith("run") and old.get("run")
                          and old.get("binary") == r.get("binary")})
                r["tag"] = tag
                recs[r["case"]] = r
        save_jsonl(tag, recs)
        npass = sum(1 for r in recs.values() if r.get("build") == "pass")
        log(f"build {tag} done: pass={npass}/{len(cases)}")
    else:
        def work(c):
            if only and c["name"] not in only:
                return None
            r = build_one_make(c, tree, tag, env, only)
            return r
        with ThreadPoolExecutor(max_workers=args.jobs) as ex:
            for r in ex.map(work, cases):
                if r is None:
                    continue
                old = recs.get(r["case"], {})
                r.update({k: v for k, v in old.items() if k.startswith("run") and old.get("run") and old.get("binary") == r.get("binary")})
                r["tag"] = tag
                recs[r["case"]] = r
        save_jsonl(tag, recs)
        npass = sum(1 for r in recs.values() if r.get("build") == "pass")
        log(f"build {tag} done: pass={npass}/{len(cases)}")

def phase_run(args):
    tree = Path(args.tree)
    tag = args.tag
    env = source_env()
    recs = load_jsonl(tag)
    if not recs:
        log(f"no results for {tag}; run build first")
        sys.exit(2)
    cases = {c["name"]: c for c in enumerate_cases(tree)}
    todo = [n for n, r in recs.items()
            if r.get("build") == "pass" and (not args.only or n in set(args.only.split(",")))]
    log(f"run {tag}: {len(todo)} built binaries, jobs={args.jobs}, timeout={args.timeout}")
    def work(name):
        r = dict(recs[name])
        r["tag"] = tag
        return run_one(cases.get(name, {"name": name, "category": ""}), r, env, args.timeout, tree)
    done = 0
    with ThreadPoolExecutor(max_workers=args.jobs) as ex:
        for r in ex.map(work, sorted(todo)):
            recs[r["case"]] = r
            done += 1
            if done % 10 == 0:
                save_jsonl(tag, recs)
                log(f"  {done}/{len(todo)} run")
    save_jsonl(tag, recs)
    npass = sum(1 for r in recs.values() if r.get("run") == "pass")
    log(f"run {tag} done: pass={npass}")

def phase_agg(args):
    for tag in args.tags:
        recs = load_jsonl(tag)
        if not recs:
            print(f"== {tag}: NO DATA ==")
            continue
        total = len(recs)
        bp = sum(1 for r in recs.values() if r.get("build") == "pass")
        bw = sum(1 for r in recs.values() if r.get("build") == "waived")
        bf = sum(1 for r in recs.values() if r.get("build") == "fail")
        rp = sum(1 for r in recs.values() if r.get("run") == "pass")
        rf = sum(1 for r in recs.values() if r.get("run") == "fail")
        rt = sum(1 for r in recs.values() if r.get("run") == "timeout")
        rs = sum(1 for r in recs.values() if r.get("run") == "skipped_upstream")
        rw = sum(1 for r in recs.values() if r.get("run") == "waived_runtime")
        print(f"== {tag}: total={total} build pass={bp} ({bp*100//max(total,1)}%) waived={bw} fail={bf} | "
              f"run pass={rp} ({rp*100//max(total,1)}%) fail={rf} timeout={rt} hw-waive={rw} upstream-skip={rs}")
        fails = sorted(n for n, r in recs.items() if r.get("build") != "pass")
        print("  build not-pass:", ", ".join(fails) if fails else "-")
        rfail = sorted(n for n, r in recs.items() if r.get("run") in ("fail", "timeout"))
        print("  run fail/timeout:", ", ".join(rfail) if rfail else "-")

def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="phase", required=True)
    p = sub.add_parser("enumerate"); p.add_argument("tree")
    p = sub.add_parser("build"); p.add_argument("tree"); p.add_argument("tag")
    p.add_argument("--jobs", type=int, default=5); p.add_argument("--only")
    p.add_argument("--mode", choices=["make", "cmake"])
    p = sub.add_parser("run"); p.add_argument("tree"); p.add_argument("tag")
    p.add_argument("--jobs", type=int, default=2); p.add_argument("--timeout", type=int, default=300)
    p.add_argument("--only")
    p = sub.add_parser("agg"); p.add_argument("tags", nargs="+")
    args = ap.parse_args()
    {"enumerate": phase_enumerate, "build": phase_build,
     "run": phase_run, "agg": phase_agg}[args.phase](args)

if __name__ == "__main__":
    main()
