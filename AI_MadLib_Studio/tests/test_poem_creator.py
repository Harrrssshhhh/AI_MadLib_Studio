import unittest
from unittest.mock import patch, MagicMock
from app import app, generate_kid_poem
import json
import requests

class PoemCreatorTestCase(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    @patch('requests.get')
    def test_generate_kid_poem_success(self, mock_get):
        # Mock successful AI response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = "The cat sat on the mat,\nIt wore a very silly hat.\nIt looked up at the moon,\nAnd ate a cookie with a spoon."
        mock_get.return_value = mock_response

        keywords = ["cat", "moon", "cookie"]
        poem = generate_kid_poem(keywords)

        self.assertIn("cat", poem.lower())
        self.assertIn("moon", poem.lower())
        self.assertIn("cookie", poem.lower())
        self.assertEqual(len(poem.split('\n')), 4)
        mock_get.assert_called_once()

    @patch('requests.get')
    def test_generate_kid_poem_timeout(self, mock_get):
        # Mock timeout
        mock_get.side_effect = requests.exceptions.Timeout()

        keywords = ["star", "bright"]
        poem = generate_kid_poem(keywords)

        # Should return fallback poem containing keywords
        self.assertIn("star", poem.lower())
        self.assertIn("bright", poem.lower())
        self.assertIn("velvet sky", poem.lower())

    def test_api_generate_poem_validation_valid(self):
        with patch('app.generate_kid_poem') as mock_gen:
            mock_gen.return_value = "A valid test poem\nLine 2\nLine 3\nLine 4"
            
            response = self.app.post('/api/generate_poem', 
                                    data=json.dumps({"keywords": "apple, banana, cherry", "mode": "AI"}),
                                    content_type='application/json')
            
            data = json.loads(response.data)
            self.assertEqual(response.status_code, 200)
            self.assertIn("poem", data)
            mock_gen.assert_called_once_with(["apple", "banana", "cherry"])

    def test_api_generate_poem_template_mode(self):
        with patch('app.generate_template_poem') as mock_gen:
            mock_gen.return_value = "A template test poem\nLine 2\nLine 3\nLine 4"
            
            response = self.app.post('/api/generate_poem', 
                                    data=json.dumps({"keywords": "apple, banana, cherry", "mode": "Template"}),
                                    content_type='application/json')
            
            data = json.loads(response.data)
            self.assertEqual(response.status_code, 200)
            self.assertIn("poem", data)
            self.assertEqual(data["poem"], "A template test poem\nLine 2\nLine 3\nLine 4")
            mock_gen.assert_called_once_with(["apple", "banana", "cherry"])

    def test_api_generate_poem_validation_too_many(self):
        response = self.app.post('/api/generate_poem', 
                                data=json.dumps({"keywords": "1, 2, 3, 4, 5, 6"}),
                                content_type='application/json')
        
        data = json.loads(response.data)
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", data)
        self.assertIn("Maximum 5", data["error"])

    def test_api_generate_poem_validation_too_long(self):
        response = self.app.post('/api/generate_poem', 
                                data=json.dumps({"keywords": "thiswordiswaytoolongtobeused"}),
                                content_type='application/json')
        
        data = json.loads(response.data)
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", data)
        self.assertIn("too long", data["error"])

    def test_api_generate_poem_validation_invalid_chars(self):
        response = self.app.post('/api/generate_poem', 
                                data=json.dumps({"keywords": "cat!"}),
                                content_type='application/json')
        
        data = json.loads(response.data)
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", data)
        self.assertIn("invalid characters", data["error"])

    def test_get_poem_creator_route(self):
        response = self.app.get('/poem_creator')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Poem Creator", response.data)

    def test_generate_template_poem_logic(self):
        from app import generate_template_poem
        keywords = ["cat", "dog", "bird", "fish"]
        poem = generate_template_poem(keywords)
        self.assertEqual(len(poem.split('\n')), 4)
        # Check if at least one keyword is present in the lowercased poem
        self.assertTrue(any(k.lower() in poem.lower() for k in keywords))

if __name__ == '__main__':
    unittest.main()
