import random
from dataclasses import dataclass
from typing import List, Dict, Optional, Set
import sys
from enum import Enum
from database import Card, CARD_DATABASE, CardType, SlotType
from deck_builder import load_and_build_deck
from gamestate import GameState

def load_deck(deck_name) -> List[Card]:
    return load_and_build_deck(f"decks/{deck_name}.txt")


if __name__ == "__main__":
    verbose = False
    if len(sys.argv) > 2:
        try:
            total_simulations = int(sys.argv[2])
        except ValueError:
            print("Error: num_runs must be a number")
            sys.exit(1)
    else:
        total_simulations = 1

    # Parse verbose flag (default False)
    if len(sys.argv) > 3:
        verbose_str = sys.argv[3].lower()
        if verbose_str in ['true', '1', 'yes', 'on']:
            verbose = True
        elif verbose_str in ['false', '0', 'no', 'off']:
            verbose = False
        else:
            print("Error: verbose must be true/false")
            sys.exit(1)
    else:
        verbose = False

    deck_name = sys.argv[1]
    num_cards = 7 if "studious" in deck_name else 5
    observed = "observed" in deck_name
    vigilant = "vigilant" in deck_name
    times_went_off = 0
    times_ran_out_of_resources = 0

    items_lowroll = []
    resources_lowroll = []
    cards_in_hand_lowroll = []

    items_medroll = []
    resources_medroll = []
    cards_in_hand_medroll = []

    items_highroll = []
    resources_highroll = []
    cards_in_hand_highroll = []

    for i in range(total_simulations):
        # Create and run simulation using deck builder
        deck = load_deck(deck_name)

        game = GameState(deck, num_cards=num_cards, num_resources=5, verbose=verbose, observed=observed, vigilant=vigilant)
        game.simulate_turn_1(mulligan_threshold=8)
        body_names = [item.name for item in game.board[SlotType.BODY]]
        backpack_count = body_names.count("Backpack") + body_names.count("Backpack (2)")
        if backpack_count > 2:
            print("something went wrong here")
        if backpack_count > 1:
            items_highroll.append(game.count_items())
            resources_highroll.append(game.resources)
        elif backpack_count == 1:
            items_medroll.append(game.count_items())
            resources_medroll.append(game.resources)
        elif backpack_count == 0:
            items_lowroll.append(game.count_items())
            resources_lowroll.append(game.resources)

    print(f"Starting cards: {num_cards}")

    import statistics
    from collections import Counter

    # Collect all data
    all_items = items_highroll + items_medroll + items_lowroll
    all_resources = resources_highroll + resources_medroll + resources_lowroll
    all_backpack_counts = ([2] * len(items_highroll) +
                           [1] * len(items_medroll) +
                           [0] * len(items_lowroll))

    print(f"Starting cards: {num_cards}")
    print(f"Total simulations: {total_simulations}")
    print(f"Completed simulations: {len(all_items)}")
    print("=" * 60)

    # Overall Statistics
    print("OVERALL STATISTICS:")
    print(f"Items - Mean: {statistics.mean(all_items):.2f}, Median: {statistics.median(all_items):.2f}")
    print(f"Items - Std Dev: {statistics.stdev(all_items):.2f}, Variance: {statistics.variance(all_items):.2f}")
    print(f"Items - Min: {min(all_items)}, Max: {max(all_items)}")
    print(f"Items - 25th percentile: {statistics.quantiles(all_items, n=4)[0]:.2f}")
    print(f"Items - 75th percentile: {statistics.quantiles(all_items, n=4)[2]:.2f}")

    print(f"\nResources - Mean: {statistics.mean(all_resources):.2f}, Median: {statistics.median(all_resources):.2f}")
    print(
        f"Resources - Std Dev: {statistics.stdev(all_resources):.2f}, Variance: {statistics.variance(all_resources):.2f}")
    print(f"Resources - Min: {min(all_resources)}, Max: {max(all_resources)}")
    print(f"Resources - 25th percentile: {statistics.quantiles(all_resources, n=4)[0]:.2f}")
    print(f"Resources - 75th percentile: {statistics.quantiles(all_resources, n=4)[2]:.2f}")

    # Backpack Distribution
    backpack_dist = Counter(all_backpack_counts)
    print(f"\nBACKPACK DISTRIBUTION:")
    for backpacks in sorted(backpack_dist.keys()):
        count = backpack_dist[backpacks]
        percentage = (count / len(all_items)) * 100
        print(f"{backpacks} backpacks: {count:4d} times ({percentage:5.1f}%)")

    # Items Distribution (Bell Curve)
    items_dist = Counter(all_items)
    print(f"\nITEMS DISTRIBUTION:")
    print("Items | Count | Percentage | Histogram")
    print("-" * 45)
    max_count = max(items_dist.values()) if items_dist else 1
    for items in sorted(items_dist.keys()):
        count = items_dist[items]
        percentage = (count / len(all_items)) * 100
        bar_length = int((count / max_count) * 30)  # Scale to 30 chars max
        histogram = "█" * bar_length
        print(f"{items:5d} | {count:5d} | {percentage:8.1f}% | {histogram}")

    # Resources Distribution
    resources_dist = Counter(all_resources)
    print(f"\nRESOURCES DISTRIBUTION:")
    print("Res | Count | Percentage | Histogram")
    print("-" * 40)
    max_count = max(resources_dist.values()) if resources_dist else 1
    for resources in sorted(resources_dist.keys()):
        count = resources_dist[resources]
        percentage = (count / len(all_resources)) * 100
        bar_length = int((count / max_count) * 30)
        histogram = "█" * bar_length
        print(f"{resources:3d} | {count:5d} | {percentage:8.1f}% | {histogram}")

    # Performance by Backpack Count
    print(f"\nPERFORMANCE BY BACKPACK COUNT:")
    categories = [
        ("No backpacks", items_lowroll, resources_lowroll),
        ("1 backpack", items_medroll, resources_medroll),
        ("2+ backpacks", items_highroll, resources_highroll)
    ]

    for name, items_data, resources_data in categories:
        if items_data:
            print(f"\n{name} ({len(items_data)} times, {len(items_data) / len(all_items) * 100:.1f}%):")
            print(
                f"  Items    - Mean: {statistics.mean(items_data):.2f}, Median: {statistics.median(items_data):.2f}, Std: {statistics.stdev(items_data):.2f}")
            print(
                f"  Resources - Mean: {statistics.mean(resources_data):.2f}, Median: {statistics.median(resources_data):.2f}, Std: {statistics.stdev(resources_data):.2f}")