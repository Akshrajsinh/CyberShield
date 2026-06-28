from datetime import datetime


def format_datetime(dt, fmt="%d %b %Y, %I:%M %p"):
    """Accepts either a datetime object OR the plain text timestamp string
    sqlite3 returns (since our schema stores datetimes as TEXT via
    datetime('now'), e.g. '2026-06-27 14:50:00')."""
    if not dt:
        return "-"
    if isinstance(dt, str):
        for candidate_fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S"):
            try:
                dt = datetime.strptime(dt, candidate_fmt)
                break
            except ValueError:
                continue
        else:
            return dt  # unrecognised format -- show raw string rather than crash
    return dt.strftime(fmt)


def seconds_to_mmss(seconds):
    seconds = int(seconds or 0)
    minutes, secs = divmod(seconds, 60)
    return f"{minutes:02d}:{secs:02d}"
