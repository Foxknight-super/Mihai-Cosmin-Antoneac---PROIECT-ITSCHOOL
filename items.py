class Item:
    """Un item câștigat de la un adversar învins. Se poate folosi o dată pe meci."""

    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.used_this_match = False

    def __str__(self) -> str:
        stare = " (folosit)" if self.used_this_match else ""
        return f"{self.name}{stare}"
