# Card Database - All available cards
from dataclasses import dataclass
from typing import List, Dict, Optional, Set
from enum import Enum

class CardType(Enum):
    ITEM = "item"
    ASSET = "asset"
    EVENT = "event"
    NON_ITEM = "non_item"
    ANY = "any"


class SlotType(Enum):
    HAND = "hand"
    ACCESSORY = "accessory"
    BODY = "body"
    ARCANE = "arcane"
    MASK = "mask"
    FOOT = "foot"
    ALLY = "ally"
    ANY = "any"
    NONE = "none"


@dataclass
class Card:
    name: str
    resource_cost: int
    mulligan_priority: int  # Lower = more likely to mulligan away
    search_priority: int
    play_priority: int  # Higher = play first
    in_play_priority_reduction: int  # How much to subtract from search/play prio when already in play
    card_type: CardType
    slot: SlotType

    def __hash__(self):
        return hash(self.name)

    @property
    def play_cost(self):
        if self.card_type == CardType.ITEM:
            return self.resource_cost - 1
        return self.resource_cost



CARD_DATABASE = {
    "Backpack": Card(
        name="Backpack",
        resource_cost=2,
        mulligan_priority=10,
        search_priority=10,
        play_priority=8,
        in_play_priority_reduction=0,
        card_type=CardType.ITEM,
        slot=SlotType.BODY
    ),
    "Backpack (2)": Card(
        name="Backpack (2)",
        resource_cost=1,
        mulligan_priority=10,
        search_priority=10,
        play_priority=10,
        in_play_priority_reduction=0,
        card_type=CardType.ITEM,
        slot=SlotType.BODY
    ),
    "Schoffner's Catalogue": Card(
        name="Schoffner's Catalogue",
        resource_cost=2,
        mulligan_priority=9,
        search_priority=9,
        play_priority=9,
        in_play_priority_reduction=4,
        card_type=CardType.ITEM,
        slot=SlotType.NONE
    ),
    "Dream Diary": Card(
        name="Dream Diary",
        resource_cost=2,
        mulligan_priority=2,
        search_priority=6,
        play_priority=6,
        in_play_priority_reduction=5,
        card_type=CardType.ITEM,
        slot=SlotType.HAND
    ),
    "Magnifying Glass": Card(
        name="Magnifying Glass",
        resource_cost=1,
        mulligan_priority=2,
        search_priority=5,
        play_priority=5,
        in_play_priority_reduction=0,
        card_type=CardType.ITEM,
        slot=SlotType.HAND
    ),
    "Arcane Enlightenment": Card(
        name="Arcane Enlightenment",
        resource_cost=2,
        mulligan_priority=7,
        search_priority=1,
        play_priority=6,
        in_play_priority_reduction=5,
        card_type=CardType.ASSET,
        slot=SlotType.ARCANE
    ),
    "Scientific Studies Grant": Card(
        name="Scientific Studies Grant",
        resource_cost=3,
        mulligan_priority=7,
        search_priority=1,
        play_priority=7,
        in_play_priority_reduction=6,
        card_type=CardType.ASSET,
        slot=SlotType.NONE
    ),
    "Deep Knowledge": Card(
        name="Deep Knowledge",
        resource_cost=0,
        mulligan_priority=9,
        search_priority=1,
        play_priority=10,
        in_play_priority_reduction=9,
        card_type=CardType.EVENT,
        slot=SlotType.NONE
    ),
    "Preposterous Sketches": Card(
        name="Preposterous Sketches",
        resource_cost=2,
        mulligan_priority=7,
        search_priority=1,
        play_priority=9,
        in_play_priority_reduction=7,
        card_type=CardType.EVENT,
        slot=SlotType.NONE
    ),
    "Daisy's Tote Bag": Card(
        name="Daisy's Tote Bag",
        resource_cost=2,
        mulligan_priority=8,
        search_priority=8,
        play_priority=8,
        in_play_priority_reduction=1,
        card_type=CardType.ITEM,
        slot=SlotType.NONE
    ),
    "Astounding Revelation": Card(
        name="Astounding Revelation",
        resource_cost=100,
        mulligan_priority=1,
        search_priority=1,
        play_priority=1,
        in_play_priority_reduction=1,
        card_type=CardType.NON_ITEM,
        slot=SlotType.NONE
    ),
    "Fingerprint Kit": Card(
        name="Fingerprint Kit",
        resource_cost=4,
        mulligan_priority=2,
        search_priority=6,
        play_priority=6,
        in_play_priority_reduction=5,
        card_type=CardType.ITEM,
        slot=SlotType.HAND
    ),
    "Chemistry Set": Card(
        name="Chemistry Set",
        resource_cost=2,
        mulligan_priority=2,
        search_priority=6,
        play_priority=6,
        in_play_priority_reduction=3,
        card_type=CardType.ITEM,
        slot=SlotType.ACCESSORY
    ),
    "Whitton Greene": Card(
        name="Whitton Greene",
        resource_cost=4,
        mulligan_priority=1,
        search_priority=1,
        play_priority=1,
        in_play_priority_reduction=1,
        card_type=CardType.ASSET,
        slot=SlotType.ALLY
    ),
    "Matchbox": Card(
        name="Matchbox",
        resource_cost=1,
        mulligan_priority=2,
        search_priority=7,
        play_priority=7,
        in_play_priority_reduction=2,
        card_type=CardType.ITEM,
        slot=SlotType.NONE
    ),
    "Mouse Mask": Card(
        name="Mouse Mask",
        resource_cost=1,
        mulligan_priority=2,
        search_priority=6,
        play_priority=6,
        in_play_priority_reduction=5,
        card_type=CardType.ITEM,
        slot=SlotType.MASK
    ),
    "Strange Solution": Card(
        name="Strange Solution",
        resource_cost=1,
        mulligan_priority=2,
        search_priority=6,
        play_priority=6,
        in_play_priority_reduction=0,
        card_type=CardType.ITEM,
        slot=SlotType.NONE
    ),
    "Grim Memoir": Card(
        name="Grim Memoir",
        resource_cost=3,
        mulligan_priority=2,
        search_priority=7,
        play_priority=7,
        in_play_priority_reduction=5,
        card_type=CardType.ITEM,
        slot=SlotType.HAND
    ),
    "The Necronomicon": Card(
        name="The Necronomicon",
        resource_cost=0,
        mulligan_priority=1,
        search_priority=1,
        play_priority=11,
        in_play_priority_reduction=1,
        card_type=CardType.ITEM,
        slot=SlotType.HAND
    ),
    "Filler": Card(
        name="Filler",
        resource_cost=10,
        mulligan_priority=1,
        search_priority=1,
        play_priority=1,
        in_play_priority_reduction=1,
        card_type=CardType.NON_ITEM,
        slot=SlotType.NONE
    ),
    "Eon Chart": Card(
        name="Eon Chart",
        resource_cost=2,
        mulligan_priority=7,
        search_priority=7,
        play_priority=7,
        in_play_priority_reduction=3,
        card_type=CardType.ITEM,
        slot=SlotType.ACCESSORY
    ),
    "Hiking Boots": Card(
        name="Hiking Boots",
        resource_cost=2,
        mulligan_priority=7,
        search_priority=7,
        play_priority=7,
        in_play_priority_reduction=3,
        card_type=CardType.ITEM,
        slot=SlotType.FOOT
    ),
    "No Stone Unturned": Card(
        name="No Stone Unturned",
        resource_cost=2,
        mulligan_priority=10,
        search_priority=1,
        play_priority=11,
        in_play_priority_reduction=1,
        card_type=CardType.EVENT,
        slot=SlotType.NONE
    ),
    "Nautical Charts": Card(
        name="Nautical Charts",
        resource_cost=3,
        mulligan_priority=2,
        search_priority=6,
        play_priority=6,
        in_play_priority_reduction=5,
        card_type=CardType.ITEM,
        slot=SlotType.HAND
    ),
    "Jeremiah Kirby": Card(
        name="Jeremiah Kirby",
        resource_cost=4,
        mulligan_priority=6,
        search_priority=1,
        play_priority=8,
        in_play_priority_reduction=5,
        card_type=CardType.ASSET,
        slot=SlotType.ALLY
    ),
    "Glimpse the Unthinkable": Card(
        name="Glimpse the Unthinkable",
        resource_cost=0,
        mulligan_priority=10,
        search_priority=1,
        play_priority=9,
        in_play_priority_reduction=5,
        card_type=CardType.EVENT,
        slot=SlotType.NONE
    ),

    "Glimpse the Unthinkable (5)": Card(
        name="Glimpse the Unthinkable (5)",
        resource_cost=0,
        mulligan_priority=10,
        search_priority=1,
        play_priority=9,
        in_play_priority_reduction=5,
        card_type=CardType.EVENT,
        slot=SlotType.ALLY
    ),
}

