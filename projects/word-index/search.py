"""Builds the index over a few short texts and runs some searches."""
from index import Index

TEXTS = {
    "Rain in the desert": """Rain in a desert is rare and violent. The ground is bare rock
        and the water does not sink in, so a storm that would pass unnoticed in a wet
        country becomes a flood. The flood arrives fast and leaves fast.""",
    "How a dam works": """A dam holds water back and lets it out slowly. The wall must
        carry the weight of the water behind it. A spillway lets the extra water pass
        when the reservoir is full, because water going over the top would destroy the dam.""",
    "Water in the city": """A city covers the ground with roofs and asphalt. Rain that
        once sank into the soil now runs straight into the drains, and the drains were
        built for a smaller city. Flood water then stands in the streets.""",
    "Reading a map": """A contour map shows height with lines. Lines close together mean
        a steep slope, and water runs down the slope. Following the lines tells you where
        the water will go long before any rain falls.""",
}


def main():
    index = Index()
    for title, text in TEXTS.items():
        index.add(title, text)
    print(f"{len(index.documents)} documents, {len(index.where)} different words\n")

    print("Searching for 'water':")
    for count, title in index.find("water"):
        print(f"  {count} times  {title}")

    print("\nDocuments holding both 'flood' and 'city':")
    print("  " + (", ".join(index.find_all("flood city")) or "none"))

    print("\nDocuments holding the phrase 'flood water':")
    print("  " + (", ".join(index.find_phrase("flood water")) or "none"))
    try:
        index.find_phrase("the water")
    except ValueError as e:
        print(f"  Refused: {e}")

    print("\nWords starting with 'wa':", ", ".join(index.suggest("wa")))
    print("Words starting with 'sl':", ", ".join(index.suggest("sl")))

    print("\nCommonest words:")
    for count, word in index.commonest():
        print(f"  {count:>3}  {word}")

    print("\nWhat it cost to build")
    print(f"  The array copied {index.documents.copies} items while growing to "
          f"{len(index.documents)}.")
    print(f"  The table has {len(index.where.buckets)} buckets for {len(index.where)} words, "
          f"the fullest holding {index.where.longest_bucket}.")
    print("  A lookup touches that bucket only, which is why it does not slow down")
    print("  as the index grows.")


if __name__ == "__main__":
    main()
