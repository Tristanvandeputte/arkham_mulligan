import random
from dataclasses import dataclass
from typing import List, Dict, Optional, Set
from enum import Enum
from database import Card, CardType, SlotType
from database_tarot import tarot_list

class GameState:
    def __init__(self, deck: List[Card], num_cards: int = 5, num_resources: int = 5, verbose=True, observed=False, vigilant=False):
        self.deck = deck.copy()
        self.hand: List[Card] = []
        self.board: Dict[SlotType, List[Card]] = {slot: [] for slot in SlotType}
        self.resources = num_resources
        self.num_starting_cards = num_cards
        # each of this is a free play, through carlson action, tarot cards and ever vigilant
        self.non_item_play_discounts = [[0, CardType.ANY]]
        if vigilant:
            # TODO: add types here?
            self.non_item_play_discounts = [[-1, CardType.ASSET], [0, CardType.ANY]]
        self.slot_limits = {
            SlotType.HAND: 2,
            SlotType.ACCESSORY: 1,
            SlotType.MASK: 1,
            SlotType.FOOT: 1,
            SlotType.ALLY: 1,
            SlotType.ARCANE: 1,
            SlotType.BODY: 3,
            SlotType.NONE: 999,
        }
        self.verbose = verbose
        self.observed = observed
        self.mulligans = 1

        # Shuffle deck and draw starting hand
        random.shuffle(self.deck)
        self.draw_cards(num_cards)

    def print(self, text):
        if self.verbose:
            print(text)

    def count_items(self) -> int:
        """Count the number of item cards on the board, excluding Schoffner's Catalogue and Backpack variants"""
        excluded_names = {"Schoffner's Catalogue", "Backpack", "Backpack (2)"}
        count = 0

        for slot_cards in self.board.values():
            for card in slot_cards:
                if (card.card_type == CardType.ITEM and
                        card.name not in excluded_names):
                    count += 1

        return count

    def draw_cards(self, num: int) -> List[Card]:
        """Draw cards from deck to hand"""
        drawn = []
        for _ in range(min(num, len(self.deck))):
            if self.deck:
                card = self.deck.pop()
                self.hand.append(card)
                drawn.append(card)
        return drawn

    def mulligan_phase(self, mulligan_threshold: int = 3):
        """
        Mulligan cards with priority <= threshold
        Lower priority = more likely to be mulliganed away
        Only keep at most 1 non-item card
        """
        self.print("=== MULLIGAN PHASE ===")
        self.print(f"Starting hand: {[card.name for card in self.hand]}")
        while self.mulligans > 0:
            # Identify cards to keep based on priority threshold
            potential_keeps = [card for card in self.hand if card.mulligan_priority > mulligan_threshold]

            # Separate items and non-items from potential keeps
            item_keeps = [card for card in potential_keeps if card.card_type == CardType.ITEM]
            non_item_keeps = [card for card in potential_keeps if card.card_type != CardType.ITEM]

            # Keep all items that meet the threshold
            cards_to_keep = item_keeps.copy()

            # Keep only the best non-item (highest mulligan priority) if any exist
            if non_item_keeps:
                best_non_item = max(non_item_keeps, key=lambda x: x.mulligan_priority)
                cards_to_keep.append(best_non_item)

            # Everything else gets mulliganed
            cards_to_mulligan = [card for card in self.hand if card not in cards_to_keep]

            self.print(f"Mulliganing {len(cards_to_mulligan)} cards: {[card.name for card in cards_to_mulligan]}")
            self.print(f"Keeping {len(cards_to_keep)} cards: {[card.name for card in cards_to_keep]}")


            random.shuffle(self.deck)
            # Set hand to kept cards and draw new ones
            self.hand = cards_to_keep
            new_cards = self.draw_cards(len(cards_to_mulligan))

            # Put mulliganed cards back in deck
            self.deck.extend(cards_to_mulligan)
            random.shuffle(self.deck)

            self.print(f"Drew {len(new_cards)} new cards: {[card.name for card in new_cards]}")
            self.mulligans -= 1
        self.print(f"Final hand: {[card.name for card in self.hand]}")

    def can_play_card(self, card: Card) -> bool:
        """Check if card can be played (enough resources and slot available)"""
        if card.play_cost > self.resources:
            return False

        # Check slot availability based on slot limits
        current_count = len(self.board[card.slot])
        if current_count >= self.slot_limits[card.slot]:
            return False

        return True

    def play_card(self, card: Card, discount=0) -> bool:
        """Play a card from hand to board"""
        if not self.can_play_card(card):
            return False

        self.hand.remove(card)
        self.board[card.slot].append(card)
        self.resources -= (card.play_cost - discount)

        self.print(f"Played {card.name} (cost: {card.play_cost}, slot: {card.slot.value})")
        self.print(f"Resources remaining: {self.resources}")

        # Apply special effects
        self.apply_card_effect(card)

        return True

    def apply_card_effect(self, card: Card):
        if card.name == "Backpack":
            self.backpack_effect(6, 3)
        elif card.name == "Backpack (2)":
            self.backpack_effect(12, 3)
        elif card.name == "No Stone Unturned":
            self.backpack_effect(len(self.deck), 1)
        elif card.name == "Schoffner's Catalogue":
            self.resources += 5
            self.print(f"  -> Gained 5 resources (now {self.resources})")
        elif card.name == "Arcane Enlightenment":
            self.slot_limits[SlotType.HAND] += 1
            self.print(f"  -> +1 hand slot (now {self.slot_limits[SlotType.HAND]})")
        elif card.name == "Scientific Studies Grant":
            self.slot_limits[SlotType.HAND] += 2
            self.print(f"  -> +2 hand slots (now {self.slot_limits[SlotType.HAND]})")
        elif card.name in ["Deep Knowledge", "Preposterous Sketches"]:
            drawn = self.draw_cards(3)
            self.print(f"  -> Drew 3 cards: {[c.name for c in drawn]}")
        elif card.name == "Daisy's Tote Bag":
            self.slot_limits[SlotType.HAND] += 2
            self.print(f"  -> +2 hand slots (now {self.slot_limits[SlotType.HAND]})")
        elif card.name == "Jeremiah Kirby":
            self.backpack_effect(len(self.deck), 1, CardType.ANY, SlotType.ANY, False)

    def backpack_effect(self, search_count: int, draw_count: 1, card_type=CardType.ITEM, slot_type=SlotType.ANY, triggers_astounding=True):
        """Handle backpack effects - get 3 best cards plus max 1 astounding revelation if present"""
        if len(self.deck) == 0:
            self.print("  -> Deck is empty, no backpack effect")
            return

        # Search top N cards
        search_cards = self.deck[-search_count:] if len(self.deck) >= search_count else self.deck[:]
        self.print(f"  -> Searching top {len(search_cards)} cards: {[c.name for c in search_cards]}")

        if not search_cards:
            return

        # Remove searched cards from deck temporarily
        for card in search_cards:
            self.deck.remove(card)

        # Check for Astounding Revelation(s) and handle ONE of them
        astounding_revelations = [card for card in search_cards if card.name == "Astounding Revelation"]
        if astounding_revelations and triggers_astounding:
            # Take the first Astounding Revelation found
            astounding_card = astounding_revelations[0]
            search_cards.remove(astounding_card)
            self.print(f"  -> Astounding Revelation found! Gaining 2 resources")
            self.resources += 2
            self.print(f"  -> Resources now: {self.resources}")

        # Get the 3 best item cards and separate non-items
        if search_cards:
            # Separate items from non-items
            if slot_type == SlotType.ANY:
                if card_type == card_type.ANY:
                    hit_cards = search_cards
                    non_hit_cards = []
                else:
                    hit_cards = [card for card in search_cards if card.card_type == card_type]
                    non_hit_cards = [card for card in search_cards if card.card_type != card_type]
            else:
                if card_type == card_type.ANY:
                    hit_cards = [card for card in search_cards if card.slot == slot_type]
                    non_hit_cards = [card for card in search_cards if card.slot != slot_type]
                else:
                    hit_cards = [card for card in search_cards if card.card_type == card_type and card.slot == slot_type]
                    non_hit_cards = [card for card in search_cards if card.card_type != card_type or card.slot != slot_type]

            # Sort items by effective play priority (higher first) and take top 3
            hit_cards.sort(key=self.get_effective_play_priority, reverse=True)
            chosen_cards = hit_cards[:draw_count]  # Take up to 3 best item cards
            remaining_hit_cards = hit_cards[draw_count:]  # Rest go back to deck

            # Add chosen item cards to hand
            for card in chosen_cards:
                self.hand.append(card)

            self.print(f"  -> Added {len(chosen_cards)} best {card_type} cards to hand: {[c.name for c in chosen_cards]}")

            # Shuffle all remaining cards back into deck (remaining items + all non-items)
            cards_to_shuffle = remaining_hit_cards + non_hit_cards
            if cards_to_shuffle:
                self.deck.extend(cards_to_shuffle)
                self.print(
                    f"  -> Shuffled {len(cards_to_shuffle)} cards back into deck ({len(remaining_hit_cards)} remaining {card_type}s + {len(non_hit_cards)} non-items)")
        else:
            self.print("  -> No regular cards found in search (only Astounding Revelation)")

        # Shuffle deck
        random.shuffle(self.deck)

    def get_cards_in_play_of_same_name(self, card: Card) -> List[Card]:
        """Get cards already in play with the same name"""
        same_name_cards = []
        for slot_cards in self.board.values():
            same_name_cards.extend([c for c in slot_cards if c.name == card.name])
        return same_name_cards

    def get_cards_in_hand_of_same_name(self, card: Card) -> List[Card]:
        """Get cards already in play with the same name"""
        return [card2 for card2 in self.hand if card2.name == card.name]

    def get_effective_play_priority(self, card: Card) -> int:
        """Get the effective play priority (considering if duplicates are in play)"""
        same_name_in_play = self.get_cards_in_play_of_same_name(card)
        same_name_in_hand = self.get_cards_in_hand_of_same_name(card)
        if same_name_in_play or same_name_in_hand:
            return card.play_priority - card.in_play_priority_reduction
        return card.play_priority

    def non_item_phase(self):
        """Play one non-item card"""
        self.print("\n=== NON-ITEM PHASE ===")

        while self.non_item_play_discounts:
            # Filter to playable non-item cards
            if self.non_item_play_discounts[0][1] == CardType.ANY:
                non_item_cards = [card for card in self.hand
                                  if card.card_type != CardType.ITEM and self.can_play_card(card)]
            else:
                non_item_cards = [card for card in self.hand
                                  if card.card_type == self.non_item_play_discounts[0][1] and self.can_play_card(card)]

            if not non_item_cards:
                self.print("No playable non-item cards, just drawing a card")
                self.draw_cards(1)
                return

            # Sort by effective play priority (higher first)
            non_item_cards.sort(key=self.get_effective_play_priority, reverse=True)

            self.print(
                f"Playable non-item cards: {[(card.name, self.get_effective_play_priority(card)) for card in non_item_cards]}")

            # Play the highest priority card
            chosen_card = non_item_cards[0]
            if chosen_card.name != "No Stone Unturned":
                self.play_card(chosen_card, self.non_item_play_discounts[0][0])
                self.non_item_play_discounts.pop(0)
            else:
                self.play_card(chosen_card)

    def item_phase(self):
        """Play items in priority order until no more can be played"""
        self.print("\n=== ITEM PHASE ===")

        while True:
            # Filter to playable item cards
            item_cards = [card for card in self.hand
                          if card.card_type == CardType.ITEM and self.can_play_card(card)]

            if not item_cards:
                self.print("No more playable item cards")
                break

            # Sort by effective play priority (higher first)
            item_cards.sort(key=self.get_effective_play_priority, reverse=True)

            self.print(
                f"Playable item cards: {[(card.name, self.get_effective_play_priority(card)) for card in item_cards]}")

            # Play the highest priority card
            chosen_card = item_cards[0]
            if not self.play_card(chosen_card):
                break

    def draw_tarot(self):
        drawn_tarot = sorted(random.sample(tarot_list, 3), key=lambda x: x.priority, reverse=True)[0]
        self.print(f"Drew tarot: {drawn_tarot.name}")
        if drawn_tarot.name == "The Magician":
            self.resources += 3
        elif drawn_tarot.name == "The Chariot":
            self.draw_cards(2)
        elif drawn_tarot.name == "Lovers":
            self.backpack_effect(len(self.deck), 1, card_type=CardType.ASSET, slot_type=SlotType.ALLY)
        elif drawn_tarot.name == "Strength":
            self.non_item_play_discounts.insert(0, [-2, CardType.ASSET])
        elif drawn_tarot.name == "The Hanged man":
            self.mulligans += 2
        elif drawn_tarot.name == "The Devil":
            self.slot_limits[drawn_tarot.slot] += 1

    def simulate_turn_1(self, mulligan_threshold: int = 3):
        """Run complete turn 1 simulation"""
        self.print("Starting Turn 1 Simulation")
        self.print(f"Initial resources: {self.resources}")

        if self.observed:
            self.draw_tarot()

        # Mulligan phase
        self.mulligan_phase(mulligan_threshold)

        # Non-item phase
        self.non_item_phase()

        # Item phase
        self.item_phase()

        # Final state
        self.print("\n=== FINAL STATE ===")
        self.print(f"Resources remaining: {self.resources}")
        self.print(f"Cards in hand: {[card.name for card in self.hand]}")
        self.print("Cards in play:")
        for slot, cards in self.board.items():
            if cards:
                self.print(f"  {slot.value}: {[card.name for card in cards]}")

