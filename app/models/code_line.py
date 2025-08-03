class CodeLine:
    def __init__(self, line: str, target: str = None):
        self.line = line
        self.target = target

    def __repr__(self):
        return f"CodeLine({self.line!r}, target={self.target!r})"
