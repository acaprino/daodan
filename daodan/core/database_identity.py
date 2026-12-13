"""Shared file identities for cached validation of SQLite read transactions."""
import os


def source_stamp(path):
    """File identity and last content/metadata change. An unavailable change clock disables reuse."""
    stat = path.stat()
    change = stat.st_ctime_ns
    if os.name == "nt":
        # Windows stat's ctime is the creation time. Get the filesystem change time so that
        # replacing bytes and restoring their mtime still invalidates the verified identity.
        import ctypes
        import msvcrt
        with path.open("rb") as handle:
            info = (ctypes.c_int64 * 5)()  # FILE_BASIC_INFO: four timestamps and file attributes
            ok = ctypes.windll.kernel32.GetFileInformationByHandleEx(
                ctypes.c_void_p(msvcrt.get_osfhandle(handle.fileno())), 0, ctypes.byref(info), ctypes.sizeof(info))
            change = info[3] if ok else 0
    return (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, change)


def database_stamp(path):
    """The database and each sidecar that can change the bytes SQLite reads."""
    stamps = []
    for candidate in (path, path.with_name(path.name + "-wal"), path.with_name(path.name + "-journal")):
        try:
            stamp = source_stamp(candidate)
        except FileNotFoundError:
            stamp = None
        if stamp is not None and not (stamp[1] and stamp[-1]):
            return None
        stamps.append(stamp)
    return tuple(stamps) if stamps[0] is not None else None
