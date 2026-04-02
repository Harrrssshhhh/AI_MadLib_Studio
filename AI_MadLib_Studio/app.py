import random
import urllib.parse
import nltk
import requests
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Ensure NLTK data is downloaded
try:
    nltk.data.find('tokenizers/punkt')
    nltk.data.find('taggers/averaged_perceptron_tagger')
except LookupError:
    nltk.download('punkt')
    nltk.download('averaged_perceptron_tagger')
    nltk.download('universal_tagset')
    nltk.download('punkt_tab')
    nltk.download('averaged_perceptron_tagger_eng')

# Custom error handler for better debugging
@app.errorhandler(500)
def internal_error(error):
    return "Internal Server Error: " + str(error), 500

@app.errorhandler(404)
def not_found_error(error):
    return "Page Not Found: " + str(error), 404

# Grammar explanations for kids
GRAMMAR_INFO = {
    "NOUN": {"type": "Noun", "explanation": "A noun is a naming word for a person, place, animal, or thing.", "color": "blue"},
    "VERB": {"type": "Verb", "explanation": "A verb is an action word. It shows what someone or something is doing.", "color": "red"},
    "ADJ": {"type": "Adjective", "explanation": "An adjective is a describing word. It tells us more about a noun.", "color": "green"},
    "PRON": {"type": "Pronoun", "explanation": "A pronoun is a word used instead of a noun to avoid repetition (like 'he', 'she', 'it').", "color": "purple"},
    "ADV": {"type": "Adverb", "explanation": "An adverb describes a verb, telling us how, when, or where an action happens.", "color": "orange"},
    "ADP": {"type": "Preposition", "explanation": "A preposition shows the relationship (like space or time) between words (like 'in', 'on', 'at').", "color": "cyan"},
    "CONJ": {"type": "Conjunction", "explanation": "A conjunction is a joiner word that connects other words or sentences (like 'and', 'but', 'or').", "color": "pink"},
    "NUM": {"type": "Number", "explanation": "A number tells us exactly how many of something there are!", "color": "yellow"}
}

def analyze_grammar(story_text):
    try:
        tokens = nltk.word_tokenize(story_text)
        tagged = nltk.pos_tag(tokens, tagset='universal')
        
        analysis = {
            "nouns": [],
            "verbs": [],
            "adjectives": [],
            "pronouns": [],
            "adverbs": [],
            "prepositions": [],
            "conjunctions": [],
            "numbers": []
        }
        
        highlighted_story = []
        explanation_table = []
        seen_words = set()

        for word, tag in tagged:
            lower_word = word.lower()
            # Wrap word with pronunciation icon if it's a grammar word
            pronounce_btn = f'<button class="pronounce-btn" onclick="pronounce(\'{word}\')"><i class="fas fa-volume-up"></i></button>'
            
            # Simplified logic to handle all grammar types
            if tag in GRAMMAR_INFO:
                info = GRAMMAR_INFO[tag]
                category_key = info['type'].lower() + 's'
                if category_key not in analysis:
                    category_key = "others" # Fallback if key doesn't match
                
                # Special cases for category keys
                if tag == 'ADP': category_key = "prepositions"
                elif tag == 'CONJ': category_key = "conjunctions"
                elif tag == 'NUM': category_key = "numbers"

                if category_key in analysis:
                    analysis[category_key].append(word)
                
                highlight_class = info['type'].lower()
                highlighted_story.append(f'<span class="grammar-word {highlight_class}" data-type="{info["type"]}" data-word="{word}">{word}{pronounce_btn}</span>')
                
                if lower_word not in seen_words:
                    explanation_table.append({"word": word, "type": info["type"], "info": info})
                    seen_words.add(lower_word)
            else:
                highlighted_story.append(word)

        # Reconstruct story with spaces, but handle punctuation
        final_story = ""
        for i, part in enumerate(highlighted_story):
            if i > 0 and part not in ".,!?;:" and not part.startswith("'"):
                final_story += " "
            final_story += part

        return analysis, final_story, explanation_table[:10] # Limit table to first 10 unique words
    except Exception as e:
        print(f"Grammar Analysis Error: {e}")
        return {}, story_text, []

# Helper to get grammar key from human type
def get_grammar_key(word_type):
    mapping = {
        "Noun": "NOUN",
        "Verb": "VERB",
        "Adjective": "ADJ",
        "Pronoun": "PRON",
        "Adverb": "ADV"
    }
    return mapping.get(word_type, "NOUN")

def generate_quiz(analysis):
    quiz = []
    all_words = []
    for category, words in analysis.items():
        for w in words:
            if len(w) > 2:
                all_words.append((w, category[:-1].capitalize())) # e.g., ("tiger", "Noun")
    
    if not all_words:
        return None
        
    random.shuffle(all_words)
    target_word, correct_type = all_words[0]
    
    options = [correct_type]
    other_types = ["Noun", "Verb", "Adjective", "Pronoun", "Adverb"]
    other_types.remove(correct_type)
    options.extend(random.sample(other_types, 2))
    random.shuffle(options)
    
    grammar_key = get_grammar_key(correct_type)
    return {
        "question": f"What type of word is '{target_word}'?",
        "options": options,
        "correct": correct_type,
        "explanation": f"'{target_word}' is a {correct_type}. {GRAMMAR_INFO[grammar_key]['explanation']}"
    }

# REAL AI Story Generation using Pollinations AI
def generate_ai_story(name, noun, verb, adjective, place, genre, level="Beginner"):
    try:
        # Complexity instructions based on level
        complexity = {
            "Beginner": "Use very simple words and short sentences (max 10 words each). No complex grammar.",
            "Intermediate": "Use descriptive adjectives and longer sentences. Include some medium-level vocabulary.",
            "Advanced": "Use complex vocabulary, varied sentence structures, and advanced grammar elements."
        }
        
        # Construct a detailed prompt for the AI
        prompt = (
            f"Write a creative and engaging {genre} short story (about 4 sentences) for kids. "
            f"Difficulty Level: {level}. Instruction: {complexity.get(level, '')}. "
            f"The main character is {name}, who is {noun}. "
            f"The story takes place in {place}. "
            f"In the story, {name} is {verb} and feeling {adjective}. "
            f"At the end, add a single sentence starting with 'Moral:' or 'Tip:' that gives a fun life lesson or learning tip based on the story."
            f"Make it fun, educational, and unique every time."
        )
        
        # Call the Pollinations AI text API with a timeout
        response = requests.get(f"https://text.pollinations.ai/{urllib.parse.quote(prompt)}?seed={random.randint(1, 10000)}", timeout=5)
        
        if response.status_code == 200:
            story = response.text.strip()
            # Clean up potential extra quotes or prefixes the AI might add
            story = story.replace('"', '').replace("Story:", "").strip()
            return story
        else:
            raise Exception("AI API returned an error")
            
    except Exception as e:
        print(f"AI Generation Error: {e}. Falling back to template logic.")
        # Fallback to the randomized template logic if the API fails
        intros = [
            f"In the heart of {place}, a legend was about to begin.",
            f"The air in {place} felt different that day, charged with a strange energy.",
            f"Nobody expected {name} to be the hero of {place}, but fate had other plans."
        ]
        actions = {
            "Funny": [f"{name} accidentally tripped over {noun} while {verb}.", f"The {noun} started {verb}, causing a hilarious chain reaction."],
            "Horror": [f"A chilling silence fell as {name} began {verb} towards {place}.", f"{name} realized the {noun} wasn't just {verb}; it was hunting."],
            "Sci-Fi": [f"The holographic {noun} malfunctioned and started {verb} in zero gravity.", f"{name} activated the {noun} by {verb} the quantum core."],
            "Adventure": [f"With the {noun} in hand, {name} began {verb} across {place}.", f"The map led to a {noun} that was {verb} in the ancient ruins."],
            "Romance": [f"Their eyes met as {name} was {verb} near {place}.", f"The {noun} was a gift, given while they were {verb} under the stars."],
            "Mystery": [f"The only clue left behind was a {noun} that kept {verb}.", f"{name} investigated why the {noun} was {verb} at midnight."]
        }
        outcomes = ["It was a moment that would be remembered forever.", "And just like that, everything changed.", "The journey had only just begun."]
        
        intro = random.choice(intros)
        action = random.choice(actions.get(genre, actions["Funny"]))
        outcome = random.choice(outcomes)
        return f"{intro} {action} {outcome}"

# Helper to generate AI interactive options
def generate_ai_options(story_context):
    try:
        prompt = (
            f"Based on this story: '{story_context}', provide exactly 3 short creative choices for what the hero should do next. "
            f"Format the output as a simple list separated by pipes, e.g., 'Choice 1|Choice 2|Choice 3'. "
            f"Keep them short (2-4 words)."
        )
        response = requests.get(f"https://text.pollinations.ai/{urllib.parse.quote(prompt)}?seed={random.randint(1, 10000)}", timeout=10)
        if response.status_code == 200:
            choices = response.text.strip().split('|')
            if len(choices) >= 3:
                return [{"label": c.strip(), "value": c.strip()} for c in choices[:3]]
    except:
        pass
    
    # Fallback options
    return [
        {"label": "Explore more", "value": "Explore more"},
        {"label": "Look around", "value": "Look around"},
        {"label": "Keep going", "value": "Keep going"}
    ]

# Template Story Mode
def generate_template_story(name, noun, verb, adjective, place):
    return f"One day {name} went to the {place}. Suddenly a {adjective} {noun} appeared and started {verb}. Everyone around was shocked."

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/student_dashboard')
def student_dashboard():
    return render_template('student_dashboard.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    return render_template('admin_dashboard.html')

@app.route('/generate', methods=['POST'])
def generate():
    if request.method == 'GET':
        return render_template('index.html')
    try:
        name = request.form.get('name', 'Adventurer')
        noun = request.form.get('noun', 'object')
        verb = request.form.get('verb', 'acting')
        adjective = request.form.get('adjective', 'strange')
        place = request.form.get('place', 'somewhere')
        genre = request.form.get('genre', 'Funny')
        level = request.form.get('level', 'Beginner')
        mode = request.form.get('mode', 'AI')

        if mode == 'Template':
            story_raw = generate_template_story(name, noun, verb, adjective, place)
        else:
            story_raw = generate_ai_story(name, noun, verb, adjective, place, genre, level)

        # Split story and moral if possible
        if "Moral:" in story_raw:
            parts = story_raw.split("Moral:")
            story = parts[0].strip()
            moral = "Moral: " + parts[1].strip()
        elif "Tip:" in story_raw:
            parts = story_raw.split("Tip:")
            story = parts[0].strip()
            moral = "Tip: " + parts[1].strip()
        else:
            story = story_raw
            moral = None

        # Educational Grammar Analysis
        analysis, highlighted_story, explanations = analyze_grammar(story)
        quiz = generate_quiz(analysis)

        # Dynamic Interactive options using AI
        options = generate_ai_options(story)

        return render_template('result.html', 
                               story=story, 
                               highlighted_story=highlighted_story,
                               explanations=explanations,
                               analysis=analysis,
                               quiz=quiz,
                               moral=moral,
                               genre=genre, 
                               options=options,
                               name=name,
                               noun=noun,
                               verb=verb,
                               adjective=adjective,
                               place=place)
    except Exception as e:
        print(f"Error in /generate: {e}")
        return f"An error occurred while generating your story: {str(e)}", 500

@app.route('/ask_question', methods=['POST'])
def ask_question():
    data = request.json
    question = data.get('question', '').lower()
    word = data.get('word', '')
    word_type = data.get('type', '')
    
    if "why" in question and word:
        grammar_key = get_grammar_key(word_type)
        # Check for special keys
        if word_type == "Preposition": grammar_key = "ADP"
        elif word_type == "Conjunction": grammar_key = "CONJ"
        elif word_type == "Number": grammar_key = "NUM"

        info = GRAMMAR_INFO.get(grammar_key, {})
        explanation = info.get('explanation', 'is a special kind of word!')
        return jsonify({"answer": f"Great question! <strong>'{word}'</strong> is a <strong>{word_type}</strong> because {explanation.lower()} It helps make the story more interesting!"})
    elif "what is a" in question:
        # Check for specific grammar terms in the question
        target_type = "NOUN"
        if "verb" in question: target_type = "VERB"
        elif "adjective" in question: target_type = "ADJ"
        elif "pronoun" in question: target_type = "PRON"
        elif "adverb" in question: target_type = "ADV"
        elif "preposition" in question: target_type = "ADP"
        elif "conjunction" in question: target_type = "CONJ"
        elif "number" in question: target_type = "NUM"
        
        info = GRAMMAR_INFO.get(target_type, {})
        explanation = info.get('explanation', 'I am not sure about that one yet, but I am learning!')
        return jsonify({"answer": f"<strong>{info.get('type', target_type.capitalize())}:</strong> {explanation}"})
    else:
        return jsonify({"answer": "I'm your story tutor! Ask me about nouns, verbs, prepositions, or any word in your story."})

@app.route('/continue_story', methods=['POST'])
def continue_story():
    try:
        choice = request.form.get('choice')
        prev_story = request.form.get('prev_story')
        name = request.form.get('name')
        genre = request.form.get('genre', 'Adventure') # Fallback to Adventure
        
        # Call AI to generate a contextual continuation
        prompt = (
            f"Continue this story for kids: '{prev_story}'. "
            f"The character '{name}' chose to: '{choice}'. "
            f"Write a short, engaging continuation (2 sentences max)."
        )
        response = requests.get(f"https://text.pollinations.ai/{urllib.parse.quote(prompt)}?seed={random.randint(1, 10000)}", timeout=10)
        
        if response.status_code == 200:
            continuation = response.text.strip().replace('"', '').strip()
        else:
            continuation = f"{name} decided to {choice} and see what happens next..."
            
        full_story = prev_story + " " + continuation
        
        # Generate new dynamic options for the next part
        new_options = generate_ai_options(full_story)
        
        return render_template('story_continue.html', 
                               continuation=continuation, 
                               full_story=full_story, 
                               genre=genre,
                               options=new_options,
                               name=name)
    except Exception as e:
        print(f"Error in /continue_story: {e}")
        return f"An error occurred while continuing your story: {str(e)}", 500

@app.route('/storybook')
def storybook():
    # In a real app, this would fetch from a database. For now, we'll use session or a global list.
    # But since we want it modular, let's just return the template.
    return render_template('storybook.html')

@app.route('/save_story', methods=['POST'])
def save_story():
    data = request.json
    # Logic to save story would go here (e.g., to a database or local file)
    return jsonify({"status": "success", "message": "Story saved to your storybook!"})

# Tense explanations for kids
TENSE_INFO = {
    "Present Simple": "Used for things that are generally true or happen regularly. (e.g., 'I play')",
    "Present Continuous": "Used for actions happening right now. (e.g., 'I am playing')",
    "Present Perfect": "Used for actions that happened at an unspecified time or started in the past and continue. (e.g., 'I have played')",
    "Past Simple": "Used for actions that were completed in the past. (e.g., 'I played')",
    "Past Continuous": "Used for actions that were ongoing in the past. (e.g., 'I was playing')",
    "Past Perfect": "Used for an action that was completed before another action in the past. (e.g., 'I had played')",
    "Future Simple": "Used for actions that will happen in the future. (e.g., 'I will play')",
    "Future Continuous": "Used for actions that will be ongoing in the future. (e.g., 'I will be playing')",
    "Future Perfect": "Used for actions that will be completed before a certain point in the future. (e.g., 'I will have played')"
}

@app.route('/tense_detection')
def tense_detection():
    return render_template('tense_detection.html')

@app.route('/analyze_tenses', methods=['POST'])
def analyze_tenses():
    data = request.json
    text = data.get('text', '')
    
    tokens = nltk.word_tokenize(text)
    tagged = nltk.pos_tag(tokens)
    
    highlighted_text = []
    explanations = []
    
    i = 0
    while i < len(tokens):
        word = tokens[i]
        tag = tagged[i][1]
        lower_word = word.lower()
        
        tense_found = None
        words_to_highlight = 1
        
        # 1. Future Tenses (will...)
        if lower_word == "will" and i + 1 < len(tokens):
            next_word = tokens[i+1].lower()
            next_tag = tagged[i+1][1]
            
            # Future Perfect: will have + VBN
            if next_word == "have" and i + 2 < len(tokens) and tagged[i+2][1] == 'VBN':
                tense_found = "Future Perfect"
                words_to_highlight = 3
            # Future Continuous: will be + VBG
            elif next_word == "be" and i + 2 < len(tokens) and tagged[i+2][1] == 'VBG':
                tense_found = "Future Continuous"
                words_to_highlight = 3
            # Future Simple: will + VB
            elif next_tag == 'VB':
                tense_found = "Future Simple"
                words_to_highlight = 2
        
        # 2. Past Tenses
        if not tense_found:
            # Past Perfect: had + VBN
            if lower_word == "had" and i + 1 < len(tokens) and tagged[i+1][1] == 'VBN':
                tense_found = "Past Perfect"
                words_to_highlight = 2
            # Past Continuous: was/were + VBG
            elif lower_word in ["was", "were"] and i + 1 < len(tokens) and tagged[i+1][1] == 'VBG':
                tense_found = "Past Continuous"
                words_to_highlight = 2
            # Past Simple: VBD
            elif tag == 'VBD':
                tense_found = "Past Simple"
        
        # 3. Present Tenses
        if not tense_found:
            # Present Perfect: have/has + VBN
            if lower_word in ["have", "has"] and i + 1 < len(tokens) and tagged[i+1][1] == 'VBN':
                tense_found = "Present Perfect"
                words_to_highlight = 2
            # Present Continuous: am/is/are + VBG
            elif lower_word in ["am", "is", "are"] and i + 1 < len(tokens) and tagged[i+1][1] == 'VBG':
                tense_found = "Present Continuous"
                words_to_highlight = 2
            # Present Simple: VBP, VBZ
            elif tag in ['VBP', 'VBZ']:
                tense_found = "Present Simple"

        if tense_found:
            highlighted_phrase = " ".join(tokens[i:i+words_to_highlight])
            tense_class = tense_found.split()[0].lower() # past, present, or future
            
            highlighted_text.append(f'<span class="tense-word {tense_class}" data-tense="{tense_found}" onclick="showTenseDetail(this)">{highlighted_phrase}</span>')
            
            if tense_found not in [e['type'] for e in explanations]:
                explanations.append({
                    "type": tense_found,
                    "explanation": TENSE_INFO.get(tense_found, ""),
                    "phrase": highlighted_phrase
                })
            
            i += words_to_highlight
        else:
            highlighted_text.append(word)
            i += 1

    # Reconstruct text with proper spacing
    final_text = ""
    for j, part in enumerate(highlighted_text):
        if j > 0 and part not in ".,!?;:" and not part.startswith("'") and not part.startswith("<span"):
            final_text += " "
        elif j > 0 and part.startswith("<span"):
             final_text += " "
        final_text += part

    return jsonify({
        "highlighted_text": final_text,
        "explanations": explanations
    })

# --- Poem Creator Feature ---

def generate_template_poem(keywords: list[str]) -> str:
    """Generates a simple, hardcoded fallback poem using provided keywords."""
    # Ensure we have enough words, filling with defaults if needed
    k = keywords + ["magic", "wonder", "story", "dream", "star"]
    k = [w.lower() for w in k]
    
    templates = [
        f"I found a {k[0]} upon the floor,\nI've never seen a {k[1]} before.\nIt started to {k[2]} and jump around,\nThe funniest {k[3]} I've ever found.",
        f"The {k[0]} is shining very bright,\nIt fills the {k[1]} with happy light.\nI'll take my {k[2]} and hold it tight,\nUntil the {k[3]} says goodnight.",
        f"Across the {k[0]} and over the hill,\nThe {k[1]} is sitting very still.\nIt wants to {k[2]} with all its might,\nA {k[3]} is such a lovely sight."
    ]
    return random.choice(templates)

def generate_kid_poem(keywords: list[str]) -> str:
    """Generates a child-friendly, 4-line AABB rhyming poem using keywords."""
    try:
        # Construct the prompt as per requirements
        keyword_str = ", ".join(keywords)
        prompt = (
            f"Write a 4-line, AABB-rhyming poem for children (age 6-10) using these words: {keyword_str}. "
            "Every word must be used at least once. "
            "Output ONLY the poem text, with no title or extra commentary."
        )
        
        # Call Pollinations AI (simulating temperature/max_tokens through prompt since it's a text API)
        # Using a fixed seed for some consistency, but adding keyword hash for variety
        seed = hash(keyword_str) % 10000
        url = f"https://text.pollinations.ai/{urllib.parse.quote(prompt)}?seed={seed}&model=openai"
        
        response = requests.get(url, timeout=5)
        
        if response.status_code == 200:
            poem = response.text.strip()
            # Clean up potential AI prefixes
            poem = poem.replace('"', '').strip()
            # Basic validation: ensure it's not empty
            if not poem:
                raise ValueError("Empty poem generated")
            return poem
        else:
            raise Exception(f"AI API returned status {response.status_code}")
            
    except Exception as e:
        print(f"Poem Generation Error: {e}. Returning fallback.")
        # Fallback poem that uses some of the keywords if possible
        k1 = keywords[0] if len(keywords) > 0 else "star"
        k2 = keywords[1] if len(keywords) > 1 else "bright"
        return f"I see a little {k1} so high,\nIt twinkles in the velvet sky.\nIt is so very {k2} and grand,\nThe prettiest thing in all the land."

@app.route('/poem_creator')
def poem_creator():
    """Renders the Poem Creator page."""
    return render_template('poem_creator.html')

@app.route('/api/generate_poem', methods=['POST'])
def api_generate_poem():
    """API endpoint to generate a poem from keywords."""
    try:
        data = request.get_json()
        if not data or 'keywords' not in data:
            return jsonify({"error": "Keywords are required"}), 400
            
        raw_keywords = data.get('keywords', '').strip()
        mode = data.get('mode', 'AI') # Default to AI mode
        
        # Validation: non-empty string
        if not raw_keywords:
            return jsonify({"error": "Please enter at least one magic word!"}), 400
            
        # Split and clean tokens
        tokens = [t.strip() for t in raw_keywords.split(',') if t.strip()]
        
        # Validation: ≤ 5 comma-separated tokens
        if len(tokens) > 5:
            return jsonify({"error": "Maximum 5 magic words allowed!"}), 400
            
        import re
        valid_keywords = []
        for token in tokens:
            # Validation: each token ≤ 12 characters
            if len(token) > 12:
                return jsonify({"error": f"Word '{token}' is too long (max 12 chars)!"}), 400
            
            # Validation: alphanumeric plus spaces/hyphens
            if not re.match(r'^[a-zA-Z0-9\s\-]+$', token):
                return jsonify({"error": f"Word '{token}' contains invalid characters!"}), 400
            
            valid_keywords.append(token)
            
        # Invoke generation based on mode
        if mode == 'Template':
            poem = generate_template_poem(valid_keywords)
        else:
            poem = generate_kid_poem(valid_keywords)
            
        return jsonify({"poem": poem}), 200
        
    except Exception as e:
        print(f"API Generate Poem Error: {e}")
        return jsonify({"error": "Something went wrong. Please try again!"}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)
