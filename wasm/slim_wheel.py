"""Make a smaller copy of a wheel for the browser: python wasm/slim_wheel.py IN.whl OUT_DIR

Drops what a browser never uses: documentation, C headers, test data and test modules. The RECORD file (the
wheel's list of files and their hashes) is rewritten to match, so pip and Pyodide accept the result.
"""
import base64
import fnmatch
import hashlib
import pathlib
import sys
import zipfile

DROP = ["*/doc/*", "*/include/*", "*/testdata/*", "*_test.py", "*/__pycache__/*"]


def slim(source: pathlib.Path, out_dir: pathlib.Path) -> pathlib.Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / source.name
    kept_records = []
    with zipfile.ZipFile(source) as zin, zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zout:
        record_name = next(n for n in zin.namelist() if n.endswith(".dist-info/RECORD"))
        for info in zin.infolist():
            name = info.filename
            if name == record_name or any(fnmatch.fnmatch(name, pattern) for pattern in DROP):
                continue
            data = zin.read(name)
            zout.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
            digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b"=").decode()
            kept_records.append(f"{name},sha256={digest},{len(data)}")
        kept_records.append(f"{record_name},,")
        zout.writestr(record_name, "\n".join(kept_records) + "\n")
    return target


if __name__ == "__main__":
    source, out_dir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    target = slim(source, out_dir)
    print(f"{source.stat().st_size / 1e6:.2f} MB -> {target.stat().st_size / 1e6:.2f} MB: {target}")
