import re
from typing import Dict, List
from database import Card, CARD_DATABASE, CardType, SlotType


def load_deck_from_file(filename: str) -> Dict[str, int]:
    """
    Load deck composition from a text file

    Supports formats:
    - "2x Magnifying Glass"
    - "1x Dream Diary"
    - "Backpack" (defaults to 1x)
    - "3 Deep Knowledge" (space instead of x)

    Args:
        filename: Path to the text file

    Returns:
        Dictionary with card names as keys and quantities as values
    """
    deck_composition = {}

    try:
        with open(filename, 'r', encoding='utf-8') as file:
            for line_num, line in enumerate(file, 1):
                line = line.strip()

                # Skip empty lines and comments
                if not line or line.startswith('#') or line.startswith('//'):
                    continue

                # Parse different formats
                quantity, card_name = parse_card_line(line)

                if card_name:
                    if card_name not in CARD_DATABASE:
                        print(f"Warning (line {line_num}): Card '{card_name}' not found in database")
                        continue

                    # Add to deck composition
                    if card_name in deck_composition:
                        deck_composition[card_name] += quantity
                    else:
                        deck_composition[card_name] = quantity
                else:
                    print(f"Warning (line {line_num}): Could not parse line: '{line}'")

    except FileNotFoundError:
        print(f"Error: File '{filename}' not found")
        return {}
    except Exception as e:
        print(f"Error reading file '{filename}': {e}")
        return {}

    return deck_composition


def parse_card_line(line: str) -> tuple[int, str]:
    """
    Parse a single line to extract quantity and card name

    Returns:
        Tuple of (quantity, card_name)
    """
    # Pattern 1: "2x Card Name" or "1x Card Name"
    match = re.match(r'^(\d+)x\s+(.+)$', line, re.IGNORECASE)
    if match:
        return int(match.group(1)), match.group(2).strip()

    # Pattern 2: "2 Card Name" or "1 Card Name" (space instead of x)
    match = re.match(r'^(\d+)\s+(.+)$', line)
    if match:
        return int(match.group(1)), match.group(2).strip()

    # Pattern 3: Just "Card Name" (defaults to 1)
    if line and not line.isdigit():
        return 1, line.strip()

    return 0, ""


def save_deck_to_file(deck_composition: Dict[str, int], filename: str):
    """
    Save deck composition to a text file in "Nx Card Name" format

    Args:
        deck_composition: Dictionary with card names and quantities
        filename: Output file path
    """
    try:
        with open(filename, 'w', encoding='utf-8') as file:
            file.write("# Arkham Horror Deck List\n")
            file.write("# Format: Quantity x Card Name\n\n")

            for card_name, quantity in sorted(deck_composition.items()):
                file.write(f"{quantity}x {card_name}\n")

        print(f"Deck saved to '{filename}'")
    except Exception as e:
        print(f"Error saving deck to '{filename}': {e}")


def build_deck(deck_list: Dict[str, int]) -> List[Card]:
    """
    Build a deck from a dictionary of card names and quantities
    Example: {"Magnifying Glass": 2, "Backpack": 1, "Deep Knowledge": 2}
    """
    deck = []
    for card_name, quantity in deck_list.items():
        if card_name not in CARD_DATABASE:
            print(f"Warning: Card '{card_name}' not found in database")
            continue

        # Create copies of the card (each copy is a separate instance)
        for i in range(quantity):
            # Create a new instance to avoid reference issues
            original = CARD_DATABASE[card_name]
            card_copy = Card(
                name=original.name,
                resource_cost=original.resource_cost,
                mulligan_priority=original.mulligan_priority,
                search_priority=original.search_priority,
                play_priority=original.play_priority,
                in_play_priority_reduction=original.in_play_priority_reduction,
                card_type=original.card_type,
                slot=original.slot,
            )
            deck.append(card_copy)

    return deck


# Integration with existing build_deck function
def load_and_build_deck(filename: str) -> List[Card]:
    """
    Load deck composition from file and build actual deck

    Args:
        filename: Path to deck file

    Returns:
        List of Card objects ready for game
    """
    deck_composition = load_deck_from_file(filename)
    return build_deck(deck_composition)  # Assuming build_deck exists
