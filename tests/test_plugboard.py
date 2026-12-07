import unittest

from components import ALPHABET, Plugboard
from machine import Enigma


class PlugboardTests(unittest.TestCase):
    def test_constructor_rejects_overlapping_pairs(self):
        for swaps in (['AB', 'AC'], ['AB', 'CB'], ['AB', 'BA']):
            with self.assertRaises(ValueError):
                Plugboard(swaps)

    def test_incremental_overlap_preserves_existing_swaps(self):
        board = Plugboard(['AB'])
        before = board.swaps.copy()
        with self.assertRaises(ValueError):
            board.update_swaps(['CD', 'AE'])
        self.assertEqual(board.swaps, before)

    def test_overlap_within_update_preserves_existing_swaps(self):
        board = Plugboard(['AB'])
        with self.assertRaises(ValueError):
            board.update_swaps(['CD', 'CE'])
        self.assertEqual(board.swaps, {'A': 'B', 'B': 'A'})

    def test_invalid_replacement_preserves_existing_swaps(self):
        board = Plugboard(['XY'])
        with self.assertRaises(ValueError):
            board.update_swaps(['AB', 'AC'], replace=True)
        self.assertEqual(board.swaps, {'X': 'Y', 'Y': 'X'})

    def test_oversized_replacement_preserves_existing_swaps(self):
        board = Plugboard(['XY'])
        board.update_swaps(['AB', 'CD', 'EF', 'GH', 'IJ', 'KL', 'MN'],
                           replace=True)
        self.assertEqual(board.swaps, {'X': 'Y', 'Y': 'X'})

    def test_valid_incremental_update(self):
        board = Plugboard(['AB'])
        board.update_swaps([('C', 'D')])
        self.assertEqual(board.swaps,
                         {'A': 'B', 'B': 'A', 'C': 'D', 'D': 'C'})

    def test_replacement_can_reuse_previously_connected_letter(self):
        board = Plugboard(['AB'])
        board.update_swaps(['AC'], replace=True)
        self.assertEqual(board.swaps, {'A': 'C', 'C': 'A'})

    def test_empty_settings(self):
        for swaps in (None, []):
            self.assertEqual(Plugboard(swaps).swaps, {})
            board = Plugboard(['AB'])
            board.update_swaps(swaps)
            self.assertEqual(board.swaps, {'A': 'B', 'B': 'A'})
            board.update_swaps(swaps, replace=True)
            self.assertEqual(board.swaps, {})

    def test_valid_pairs_are_self_inverse_and_round_trip(self):
        swaps = [('A', 'B'), ('C', 'D'), ('X', 'Z')]
        board = Plugboard(swaps)
        for letter in ALPHABET:
            mapped = board.swaps.get(letter, letter)
            self.assertEqual(board.swaps.get(mapped, mapped), letter)
        text = ALPHABET * 5
        cipher = Enigma(swaps=swaps).encipher(text)
        self.assertEqual(Enigma(swaps=swaps).decipher(cipher), text)

    def test_machine_set_plugs_rejects_overlap_atomically(self):
        machine = Enigma(swaps=['AB'])
        with self.assertRaises(ValueError):
            machine.set_plugs(['CD', 'AE'])
        self.assertEqual(machine.plugboard.swaps, {'A': 'B', 'B': 'A'})


if __name__ == '__main__':
    unittest.main()
