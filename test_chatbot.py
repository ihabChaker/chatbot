import unittest
import os
import json
from text_processor import tokenize, remove_stop_words, detect_intent, extract_entities, generate_response
import data_manager

class TestTextProcessor(unittest.TestCase):

    def test_tokenize(self):
        text = "Bonjour ! Je voudrais réserver une salle, s'il vous plaît."
        tokens = tokenize(text)
        expected = ['bonjour', 'je', 'voudrais', 'reserver', 'une', 'salle', 'sil', 'vous', 'plait']
        self.assertEqual(tokens, expected)

    def test_typo_correction(self):
        text = "je vx rsvr ajd"
        tokens = tokenize(text)
        expected = ['je', 'veux', 'reserver', "aujourd'hui"]
        self.assertEqual(tokens, expected)

    def test_remove_stop_words(self):
        tokens = ['je', 'voudrais', 'reserver', 'une', 'salle', 'demain']
        filtered = remove_stop_words(tokens)
        expected = ['reserver', 'salle', 'demain']
        self.assertEqual(filtered, expected)

    def test_detect_intent_reservation(self):
        tokens = ['reserver', 'salle', 'demain']
        intent, score = detect_intent(tokens)
        self.assertEqual(intent, 'RESERVATION')
        self.assertGreater(score, 0)

    def test_detect_intent_unknown(self):
        tokens = ['bonjour', 'pizza', 'merci']
        intent, score = detect_intent(tokens)
        self.assertEqual(intent, 'UNKNOWN')

    def test_extract_entities_complete(self):
        text = "Je veux réserver pour demain à 14h30 pour salle A"
        entities = extract_entities(text)
        self.assertEqual(entities.get('date'), 'demain')
        self.assertEqual(entities.get('heure'), '14h30')
        self.assertEqual(entities.get('salle'), 'A')

    def test_extract_entities_invalid_hour(self):
        text = "réservation à 25h99"
        entities = extract_entities(text)
        self.assertNotIn('heure', entities)

class TestDataManager(unittest.TestCase):

    def setUp(self):
        # Use a temporary file for tests
        self.test_db = "test_reservations.json"
        data_manager.DB_FILE = self.test_db
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    def test_add_and_check_reservation(self):
        # Should succeed the first time
        success = data_manager.add_reservation('demain', '14h', 'A')
        self.assertTrue(success)

        # Should fail the second time for the same slot
        success2 = data_manager.add_reservation('demain', '14h', 'A')
        self.assertFalse(success2)

        # Different room should succeed
        success3 = data_manager.add_reservation('demain', '14h', 'B')
        self.assertTrue(success3)

    def test_format_reservations(self):
        data_manager.add_reservation('mardi', '10h', 'C')
        output = data_manager.format_reservations()
        self.assertIn('mardi', output)
        self.assertIn('10h', output)
        self.assertIn('Salle C', output)

if __name__ == '__main__':
    unittest.main()
