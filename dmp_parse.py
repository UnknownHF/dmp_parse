import argparse
from minidump.minidumpfile import MinidumpFile


def parse_minidump(file_path):
    try:
        dmp = MinidumpFile.parse(file_path)
    except Exception as e:
        print(f"Error parsing minidump file: {e}")
        return

    # 1. System Info
    if dmp.sysinfo:
        print("--- System Info ---")
        print(
            f"OS Version: {dmp.sysinfo.MajorVersion}.{dmp.sysinfo.MinorVersion} (Build {dmp.sysinfo.BuildNumber})"
        )
        print(f"Architecture: {dmp.sysinfo.ProcessorArchitecture}")

    # 2. Crash Exception
    if dmp.exception:
        print("\n--- Crash Exception ---")
        records = getattr(
            dmp.exception,
            "list",
            getattr(dmp.exception, "exception_records", None),
        )

        if records:
            primary_exception = records[0]
            print(f"Thread ID that crashed: {primary_exception.ThreadId}")

            # Safe extraction of the code
            exc_obj = primary_exception.ExceptionRecord.ExceptionCode
            # Try to grab .value if it exists, otherwise dump it as a string
            exc_code = getattr(exc_obj, "value", str(exc_obj))

            if isinstance(exc_code, int):
                print(f"Exception Code: {hex(exc_code)}")
            else:
                print(f"Exception Code: {exc_code}")

            print(
                f"Exception Address: {hex(primary_exception.ExceptionRecord.ExceptionAddress)}"
            )

    # 3. Loaded Modules
    if dmp.modules:
        print(f"\n--- Loaded Modules ({len(dmp.modules.modules)}) ---")
        # Removed the [:5] slice to print every module
        for mod in dmp.modules.modules:
            print(f"{mod.name} - Base Address: {hex(mod.baseaddress)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Parse Windows minidump (.dmp) files and extract crash details."
    )
    parser.add_argument(
        "file_path",
        help="Path to the minidump file (e.g., C:\\path\\to\\file.dmp)",
    )

    args = parser.parse_args()

    parse_minidump(args.file_path)
