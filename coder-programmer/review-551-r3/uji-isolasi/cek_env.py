import sys
from importlib.metadata import version, PackageNotFoundError
print(sys.executable)
print(sys.prefix)
try:
    print(version("requests"))
except PackageNotFoundError:
    print("requests tidak terpasang")
