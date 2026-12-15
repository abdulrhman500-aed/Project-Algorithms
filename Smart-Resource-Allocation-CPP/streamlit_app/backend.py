from __future__ import annotations
import ctypes, os, platform, subprocess, shutil
from pathlib import Path
from dataclasses import dataclass

ROOT = Path(__file__).resolve().parents[1]
APP_DIR = Path(__file__).resolve().parent

class CProduct(ctypes.Structure):
    _fields_ = [("id", ctypes.c_int), ("price", ctypes.c_double), ("weight", ctypes.c_int),
                ("priority", ctypes.c_int), ("expectedProfit", ctypes.c_double)]

class CppBackend:
    def __init__(self):
        self.lib = None
        self.error = None
        self._load()

    def _load(self):
        system = platform.system().lower()
        ext = ".dll" if system == "windows" else (".dylib" if system == "darwin" else ".so")
        out = APP_DIR / ("sra_backend" + ext)
        if not out.exists():
            compiler = shutil.which("g++") or shutil.which("clang++")
            if not compiler:
                self.error = "C++ compiler (g++ or clang++) was not found."
                return
            cmd = [compiler, "-std=c++17", "-O2"]
            if system == "windows": cmd += ["-shared", "-o", str(out)]
            else: cmd += ["-shared", "-fPIC", "-o", str(out)]
            cmd += [str(APP_DIR / "cpp_bridge.cpp"), str(ROOT / "src" / "Algorithms.cpp"),
                    str(ROOT / "src" / "Knapsack.cpp"), "-I", str(ROOT / "include")]
            try:
                subprocess.run(cmd, check=True, capture_output=True, text=True, cwd=ROOT)
            except Exception as e:
                self.error = str(e)
                return
        try:
            self.lib = ctypes.CDLL(str(out))
            self.lib.sra_sort.argtypes = [ctypes.POINTER(CProduct), ctypes.c_int, ctypes.c_int, ctypes.c_int]
            self.lib.sra_sort.restype = ctypes.c_int
            self.lib.sra_select.argtypes = [ctypes.POINTER(CProduct), ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.POINTER(CProduct)]
            self.lib.sra_select.restype = ctypes.c_int
            self.lib.sra_median.argtypes = [ctypes.POINTER(CProduct), ctypes.c_int]
            self.lib.sra_median.restype = ctypes.c_double
            self.lib.sra_knapsack.argtypes = [ctypes.POINTER(CProduct), ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_int), ctypes.c_int, ctypes.POINTER(ctypes.c_double), ctypes.POINTER(ctypes.c_int)]
            self.lib.sra_knapsack.restype = ctypes.c_int
        except Exception as e: self.error = str(e)

    @property
    def available(self): return self.lib is not None

    def _array(self, rows):
        arr = (CProduct * len(rows))()
        for i, p in enumerate(rows):
            get = (lambda k: p[k]) if isinstance(p, dict) else (lambda k: getattr(p, k))
            arr[i] = CProduct(int(get("id")), float(get("price")), int(get("weight")), int(get("priority")), float(get("expected_profit")))
        return arr

    def sort(self, rows, key="price", algorithm="merge"):
        arr = self._array(rows); ok = self.lib.sra_sort(arr, len(rows), 0 if key == "price" else 1, 0 if algorithm == "merge" else 1)
        if not ok: raise RuntimeError("C++ sorting operation failed")
        return [{"id":x.id,"price":x.price,"weight":x.weight,"priority":x.priority,"expected_profit":x.expectedProfit} for x in arr]

    def select(self, rows, k, key="price"):
        arr=self._array(rows); out=CProduct()
        if not self.lib.sra_select(arr,len(rows),int(k),0 if key=="price" else 1,ctypes.byref(out)): raise ValueError("k is outside the valid range")
        return {"id":out.id,"price":out.price,"weight":out.weight,"priority":out.priority,"expected_profit":out.expectedProfit}

    def median(self, rows):
        arr=self._array(rows); return float(self.lib.sra_median(arr,len(rows)))

    def knapsack(self, rows, capacity):
        arr=self._array(rows); idx=(ctypes.c_int*len(rows))(); profit=ctypes.c_double(); weight=ctypes.c_int()
        count=self.lib.sra_knapsack(arr,len(rows),int(capacity),idx,len(rows),ctypes.byref(profit),ctypes.byref(weight))
        if count < 0: raise ValueError("Knapsack failed. Check that weights and capacity are non-negative.")
        return {"profit":profit.value,"weight":weight.value,"indices":list(idx[:count])}

cpp = CppBackend()
