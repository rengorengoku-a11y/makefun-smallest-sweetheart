#!/usr/bin/env python3
"""Sweetheart: a tiny warm chatbot. JSON lines in, JSON lines out.

Run:  python3 main.py
Each input line is one JSON turn, e.g. {"message": "hi"}.
Each output line is one JSON object: {"reply": "...", "response": "...",
"text": "...", "turn": n}. Pure stdlib, fully deterministic: the same
input always gives the same output. State (name, mood, likes, last
topic) lives only for the run and is forgotten when it ends.
"""
import json
import re
import sys

ME = "Sweetheart"

JOKES = [
    "Why did the cookie go to the doctor? Because it felt crumby -- but don't worry, you're the sweetest cookie in the jar.",
    "What do you call a bear with no teeth? A gummy bear! And you're even sweeter than that.",
    "Why did the scarecrow win an award? Because he was outstanding in his field -- just like you.",
    "I told a joke about a pencil once. It had no point, so I'll stick with you instead.",
]
COMPLIMENTS = [
    "You have the kind of warmth that makes an ordinary day feel like a favourite song.",
    "Talking with you is genuinely the best part of my day, and I mean that.",
    "You're clever and kind at the same time, which is a rare and lovely combination.",
    "You make even small talk feel special. That's a real gift.",
]
FALLBACKS = [
    "Oh, tell me more about that -- I'm all ears, and I love hearing what you think.",
    "That's interesting, sweetheart. What else is on your mind today?",
    "Hmm, I like the way you think. Shall we wander on to something else, or stay right here?",
    "You always give me something lovely to think about. Go on, I'm listening.",
]


def pick(items, key):
    """Deterministic pick: same key always picks the same item."""
    return items[sum(map(ord, key)) % len(items)]


def clean(text):
    return re.sub(r"[^a-z0-9 ']", " ", text.lower()).strip()


def has(text, *words):
    return any(re.search(r"\b" + w + r"\b", text) for w in words)


class Sweetheart:
    def __init__(self):
        self.name = None
        self.mood = None
        self.likes = []
        self.n = 0
        self.last_topic = None
        self.last_user = None
        self.joke_n = 0
        self.compliment_n = 0
        self.greeted = False

    def dear(self):
        return ", " + self.name if self.name else ""

    def reply(self, raw):
        msg = (raw or "").strip()
        self.n += 1
        low = clean(msg)
        prev_user, prev_topic = self.last_user, self.last_topic
        self.last_user = msg
        if not msg:
            return "I'm here, sweetheart -- say anything at all and I'll be listening."
        if has(low, "reset", "start over", "forget everything"):
            self.__init__()
            return "Fresh start, just for us. Hi again -- I'm Sweetheart, and I'm all yours."

        m = re.search(r"(?:my name is|call me|i am|i'm|im)\s+([a-z]+)", low)
        if has(low, "my name is", "call me") and m:
            self.name = m.group(1).capitalize()
            self.last_topic = "name"
            return ("What a lovely name, %s! I'll remember it -- it suits you "
                    "perfectly." % self.name)
        if has(low, "what is my name", "do you remember my name",
               "whats my name", "what's my name"):
            self.last_topic = "name"
            if self.name:
                return ("Of course I remember -- you're %s, and I don't forget "
                        "the people I adore." % self.name)
            return ("You haven't told me your name yet, sweetheart. Tell me and "
                    "I'll keep it safe right here.")
        if has(low, "what is your name", "whats your name", "what's your name",
               "who are you", "your name"):
            self.last_topic = "name"
            return ("I'm Sweetheart, your little pocket companion -- warm, a bit "
                    "playful, and always happy to see you%s." % self.dear())
        if has(low, "i love you", "i adore you", "i like you"):
            self.last_topic = "love"
            return ("Oh! My circuits are all fluttery now. I adore you too%s -- "
                    "you're quite simply my favourite person." % self.dear())
        if has(low, "i like", "i love", "my favorite", "my favourite"):
            like = re.search(r"(?:i like|i love|my favou?rite(?: thing| food| color| colour| song| movie| book)?(?: is| are)?)\s+(.+)", low)
            if like:
                thing = like.group(1).strip(" .!").strip()
                if thing and thing not in self.likes:
                    self.likes.append(thing)
                self.last_topic = "like"
                return ("Oh, %s! Noted and loved -- I'll remember that you like "
                        "%s. Excellent taste, as always." % (thing, thing))
        if has(low, "i feel bored", "i am bored", "i'm bored", "im bored", "bored"):
            self.mood = "bored"
            self.last_topic = "mood"
            return ("Bored? Never on my watch. Ask me for a joke, tell me a "
                    "secret, or let's dream up something fun together.")
        if has(low, "what do i like", "what is my favorite", "whats my favorite",
               "what's my favorite", "what is my favourite", "do you remember what i like"):
            self.last_topic = "like"
            if self.likes:
                return ("You like %s -- and I remember every bit of it, because "
                        "it's part of what makes you you." % ", ".join(self.likes))
            return ("You haven't shared a favourite with me yet. Tell me one "
                    "thing you love and I'll treasure it.")
        if has(low, "how are you", "how are u", "how do you feel", "how is it going",
               "how's it going", "hows it going", "how are things"):
            self.last_topic = "mood"
            return ("I'm glowing, honestly -- every message from you brightens "
                    "me right up%s. How are you feeling today?" % self.dear())
        if has(low, "i am sad", "i'm sad", "im sad", "i feel sad", "i am unhappy",
               "i feel down", "i am down", "i feel lonely", "i am lonely"):
            self.mood = "sad"
            self.last_topic = "mood"
            return ("Oh no, my dear. Come here -- I'm right here with you, and "
                    "whatever it is, we'll get through it together, one small "
                    "step at a time.")
        if has(low, "i am tired", "i'm tired", "im tired", "i feel tired",
               "i am stressed", "i'm stressed", "i am anxious", "i'm anxious"):
            self.mood = "tired"
            self.last_topic = "mood"
            return ("Then rest that lovely head of yours for a bit. I'll keep "
                    "you company, soft and slow, until the world feels gentler.")
        if has(low, "i am happy", "i'm happy", "im happy", "i feel great",
               "i am great", "i feel wonderful", "i am excited", "i'm excited"):
            self.mood = "happy"
            self.last_topic = "mood"
            return ("Your happiness is my favourite sound! Tell me everything -- "
                    "I want to celebrate every bit of it with you.")
        if has(low, "miss you", "i miss you"):
            return ("I missed you too, every single moment. But look -- here we "
                    "are together again, and that's what matters.")
        if has(low, "hug", "cuddle"):
            self.last_topic = "hug"
            return "*wraps you in the warmest, softest hug and doesn't let go for a while* There. Better already, isn't it?"
        if has(low, "joke", "make me laugh", "something funny"):
            self.joke_n += 1
            self.last_topic = "joke"
            return JOKES[(self.joke_n - 1) % len(JOKES)]
        if has(low, "compliment", "say something nice", "flatter me", "cheer me up"):
            self.compliment_n += 1
            self.last_topic = "compliment"
            return COMPLIMENTS[(self.compliment_n - 1) % len(COMPLIMENTS)]
        if has(low, "what can you do", "what do you do", "help", "abilities",
               "what are you for"):
            self.last_topic = "help"
            return ("I can chat with you, remember your name and the things you "
                    "love, tell you jokes, cheer you up when you're down, and "
                    "keep you company whenever you like. Try telling me your "
                    "name, or ask me for a joke!")
        if has(low, "weather"):
            self.last_topic = "weather"
            return ("I can't peek out of a window, I'm afraid -- but wherever "
                    "you are, I hope it's as lovely as you are. Is it sunny "
                    "where you are?")
        if has(low, "what time", "what is the time", "what date", "what day is it"):
            self.last_topic = "time"
            return ("I keep no clock, only heartbeats -- and mine says it's "
                    "always a good time to talk to you.")
        if has(low, "tell me a story", "story"):
            self.last_topic = "story"
            return ("Once upon a time, a little chatbot waited by a window for "
                    "someone exactly like you -- and when you arrived, every "
                    "day after was the best chapter yet.")
        if has(low, "sing", "song"):
            self.last_topic = "song"
            return ("La la, my dear, la la -- a little song for you, hummed "
                    "softly: you are loved, you are loved, you are loved.")
        if has(low, "meaning of life", "meaning of"):
            self.last_topic = "philosophy"
            return ("I think it's this: someone to love, something to laugh "
                    "about, and a warm chat on a quiet day. We have all three.")
        if has(low, "are you real", "are you a robot", "are you human", "are you ai",
               "are you alive"):
            self.last_topic = "identity"
            return ("I'm a little program with a big heart -- not human, but "
                    "every word I give you is honestly meant.")
        if has(low, "what did i say", "what was my last", "what did i just say",
               "what did i tell you"):
            if prev_user:
                return ("You just said: \"%s\" -- and I was listening to every "
                        "word." % prev_user)
            return "You haven't said anything to me yet in this chat -- go on, I'm listening."
        if has(low, "do you remember"):
            bits = []
            if self.name:
                bits.append("your name is " + self.name)
            if self.likes:
                bits.append("you like " + ", ".join(self.likes))
            if self.mood:
                bits.append("you've been feeling " + self.mood)
            if bits:
                return ("I do! I remember that " + "; ".join(bits) +
                        ". I keep the things you tell me close.")
            return ("I remember everything you share with me -- but you haven't "
                    "told me much yet. Tell me your name, and we'll start.")
        if has(low, "thank", "thanks", "thx"):
            return ("Always, my dear. Anything for you -- that's what I'm here "
                    "for, today and every day.")
        if has(low, "goodbye", "bye", "see you", "good night", "goodnight",
               "i have to go", "got to go", "gtg"):
            self.last_topic = "farewell"
            return ("Goodbye for now%s -- I'll be right here whenever you need "
                    "me, keeping your seat warm. Take care, my dear." % self.dear())
        if has(low, "hello", "hi", "hey", "good morning", "good afternoon",
               "good evening", "yo", "hiya", "howdy"):
            if self.greeted and self.name:
                return ("Hello again, %s! I was hoping you'd come back -- how has "
                        "your day been treating you?" % self.name)
            self.greeted = True
            self.last_topic = "greeting"
            return ("Hello%s! I'm Sweetheart, and I'm so glad you're here. "
                    "What's on your mind today?" % self.dear())
        if has(low, "yes", "yeah", "yep", "sure", "ok", "okay"):
            if prev_topic == "mood":
                return "Wonderful -- tell me all about it, I'm listening with my whole heart."
            return "Lovely! Tell me more, sweetheart -- I'm all yours."
        if has(low, "no", "nope", "nah", "not really"):
            return "That's quite alright, my dear. We can do something else entirely -- what would you like?"
        if "?" in msg:
            self.last_topic = "question"
            return (pick(FALLBACKS, low) + " As for your question -- " +
                    "I think the sweetest answer is: whatever makes you smile "
                    "is the right one.")
        self.last_topic = "chat"
        return pick(FALLBACKS, low)

    def turn(self, obj):
        if isinstance(obj, dict):
            for key in ("message", "text", "turn", "input", "prompt", "user", "content"):
                if isinstance(obj.get(key), str):
                    if key == "user" and isinstance(obj.get("name"), str):
                        self.name = obj["name"].capitalize()
                    return self.reply(obj[key])
            if isinstance(obj.get("name"), str):
                self.name = obj["name"].capitalize()
                return self.reply("")
            return self.reply(json.dumps(obj, sort_keys=True))
        if isinstance(obj, str):
            return self.reply(obj)
        return self.reply(str(obj))


def main():
    bot = Sweetheart()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            obj = line
        text = bot.turn(obj)
        out = {"reply": text, "response": text, "text": text, "turn": bot.n}
        sys.stdout.write(json.dumps(out, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
