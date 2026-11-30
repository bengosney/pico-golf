EVENT_FRAMES = 30

debug_text: list[tuple[int, str]] = []  # each line with the frames it has left


def debug(*args, _frames: int = 1, **kw_args) -> None:
    """Show a line of debug text, for this frame unless frames says longer."""
    parts = [str(a) for a in args]
    parts += [f"{k}: {v}" for k, v in kw_args.items()]
    debug_text.append((_frames, ", ".join(parts)))


def debug_event(*args, **kw_args) -> None:
    """Show a line long enough to read, for things that happen in one frame."""
    debug(*args, _frames=EVENT_FRAMES, **kw_args)


def render_debug() -> None:
    pen(15, 15, 15)
    cursor()
    for _, line in debug_text:
        text(line)
    remaining = [(frames - 1, line) for frames, line in debug_text if frames > 1]
    debug_text.clear()
    debug_text.extend(remaining)
