from database import SlotType
from dataclasses import dataclass

@dataclass
class Tarot:
    name: str
    priority: int
    slot: SlotType = SlotType.HAND

    def __hash__(self):
        return hash(self.name)

#priority will just be used to indicate how good a card is
tarot_list=[
    Tarot(name="The Chariot", priority=20), # +2 cards in opening hand
    Tarot(name="The Hanged man", priority=21), # +2 mulligans
    Tarot(name="Strength", priority=19), # game start play an asset at -2 cost
    Tarot(name="The Lovers", priority=18), # Search for ally card at start
    Tarot(name="The Devil", priority=18), # +1 slot of choice
    Tarot(name="The Magician", priority=16), # +3 resources
    Tarot(name="The Fool", priority=15), # +2 xp
    Tarot(name="The High Priestess", priority=6), # +1 int first test
    Tarot(name="The Empress", priority=5), # +1 foot first test
    Tarot(name="The Emperor", priority=4), # +1 fight first test
    Tarot(name="The Hierophant", priority=10), # +1 will first test
    Tarot(name="The Hermit", priority=0), # max hand size +3
    Tarot(name="Wheel of Fortune", priority=10), # tentacles to 0
    Tarot(name="Justice", priority=10), # -1 doom
    Tarot(name="Death", priority=10), # +1 health
    Tarot(name="Temperance", priority=10), # +1 sanity
    Tarot(name="The Tower", priority=10), # remove basic weakness
    Tarot(name="The Star", priority=10), # heal on elder sign
    Tarot(name="The Moon", priority=1), # reshuffle discard into deck sooner
    Tarot(name="The Sun", priority=10), # +2 actions first turn
    Tarot(name="Judgement", priority=10), # skull to 0
    Tarot(name="The World", priority=10), # -1 trauma
]