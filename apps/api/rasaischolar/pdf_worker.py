"""One document per process. Communicate only via pipes. Never receive API secrets."""
import sys


def restrict():
    limit = 256 * 1024 * 1024
    if sys.platform == "win32":
        import win32job
        import win32api
        job = win32job.CreateJobObject(None, "")
        kind = win32job.JobObjectExtendedLimitInformation
        info = win32job.QueryInformationJobObject(job, kind)
        info["BasicLimitInformation"]["LimitFlags"] |= win32job.JOB_OBJECT_LIMIT_PROCESS_MEMORY
        info["ProcessMemoryLimit"] = limit
        win32job.SetInformationJobObject(job, kind, info)
        win32job.AssignProcessToJobObject(job, win32api.GetCurrentProcess())
        return job
    import resource
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    resource.setrlimit(resource.RLIMIT_CPU, (8, 8))


def read_pdf():
    guard = restrict()
    import pymupdf
    pymupdf.TOOLS.mupdf_display_errors(False)
    pymupdf.TOOLS.mupdf_display_warnings(False)
    raw = sys.stdin.buffer.read(5_000_001)
    if len(raw) > 5_000_000 or not raw.startswith(b"%PDF-"):
        return 2
    with pymupdf.open(stream=raw, filetype="pdf") as doc:
        if not doc.is_pdf or doc.is_repaired or doc.needs_pass or doc.embfile_count():
            return 2
        if not 1 <= doc.page_count <= 20:
            return 3
        pages = []
        count = 0
        for page in doc:
            text = page.get_text("text", sort=True)
            count += len(text) + 1
            if count > 100_000:
                return 3
            pages.append(text)
        sys.stdout.buffer.write("\n".join(pages).encode("utf8"))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(read_pdf())
    except Exception:
        sys.exit(2)
