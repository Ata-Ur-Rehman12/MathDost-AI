from __future__ import annotations

import math
import os
import random
import re
from typing import Any

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Math Dost - AI Maths Tutor",
    page_icon="🧮",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def _get_secret(key: str, default: str = "") -> str:
    try:
        if key in st.secrets:
            return str(st.secrets[key]).strip()
    except Exception:
        pass
    return os.getenv(key, default).strip()


# ---------------------------------------------------------
# 1. Localization Data (4 Languages)
# ---------------------------------------------------------
LANG_META = {
    "roman_ur": {"label": "Roman Urdu", "heading": "🗣️ Roman Urdu", "lang_word": "Zaban", "rtl": False},
    "sd": {"label": "سنڌي", "heading": "🌷 سنڌي (Sindhi)", "lang_word": "ٻولي", "rtl": True},
    "pa": {"label": "پنجابی", "heading": "🌾 پنجابی (Punjabi)", "lang_word": "زبان", "rtl": True},
    "en": {"label": "English", "heading": "📘 English", "lang_word": "Language", "rtl": False},
}

STRINGS: dict[str, dict[str, Any]] = {
    "roman_ur": {
        "tagline": "Math ko banao easy aur fun! • رياضي سکو • ریاضی سکھو",
        "lang_sec": "Languages",
        "course_sec": "Course Sections (Pehle Seekho, Phir Quiz)",
        "tabs": ["🧮 Solver", "💬 AI Tutor", "📚 Learn & Practice", "🎯 Quiz (100)"],
        "solver_h": "Apna Math sawal likho",
        "solver_badge": "BODMAS + AI Ready",
        "solver_ph": "Maslan 5 × 6 ya (4 + 6) × 2",
        "solver_hint": "Enter ya Solve dabayein",
        "solve_btn": "Solve ✨",
        "clear_btn": "Clear",
        "op_label": "Quick Signs:",
        "compare_btn": "Compare All (4 Languages)",
        "single_btn": "Show Only Selected Language",
        "answer_pre": "✅ Final Answer:",
        "err_alpha": "Alphabets allowed nahi hain — sirf numbers aur (+, -, ×, ÷) use karein.",
        "err_empty": "Pehle koi numbers aur sign likho, maslan 5 × 6.",
        "err_zero": "Zero se divide nahi ho sakta.",
        "err_invalid": "Poora sawal likho, maslan 5 × 6 ya (4 + 6) × 2.",
        "chat_h": "💬 Math Dost AI Tutor",
        "chat_sub": "Apna math sawal, word problem, ya table trick poochhein!",
        "chat_ph": "Sawal likhein: 25 + 14 samjhao ya Fraction kya hai?",
        "chat_send": "Send ➤",
        "chat_clear": "Clear Chat",
        "chat_welcome": "Assalam-o-Alaikum! Main Math Dost hoon 😊\nMujh se koi bhi math sawal, word problem, ya table trick poochho!",
        "starters": ["25 + 14 samjhao", "Fraction kya hota hai?", "7 × 8 kaise yaad karein?", "(10 + 5) × 2"],
        "learn_h": "📚 Learn & Practice Maths Topics",
        "practice_h": "✍️ Practice Window",
        "new_q": "🔄 Naye Sawal",
        "prev_t": "⬅️ Pichla",
        "next_t": "Agla ➡️",
        "check_btn": "Check",
        "quiz_h": "🎯 Maths Quiz (Max Score: 100)",
        "submit_btn": "Submit",
        "play_again": "Play Again",
        "footer": "Made with 💖 for young learners across Pakistan | Math Dost",
    },
    "sd": {
        "tagline": "رياضي کي آسان ۽ مزيدار نموني سکو • Roman Urdu • پنجابی",
        "lang_sec": "Languages",
        "course_sec": "ڪورس جا حصا (پهرين سکو، پوءِ ڪوئز)",
        "tabs": ["🧮 حل ڪندڙ", "💬 AI استاد", "📚 سکو ۽ مشق", "🎯 ڪوئز (100)"],
        "solver_h": "پنهنجو رياضي جو سوال لکو",
        "solver_badge": "BODMAS + AI تيار",
        "solver_ph": "جيئن 5 × 6 يا (4 + 6) × 2",
        "solver_hint": "Enter يا Solve دٻايو",
        "solve_btn": "حل ڪريو ✨",
        "clear_btn": "صاف ڪريو",
        "op_label": "تيز نشان:",
        "compare_btn": "سڀ 4 ٻوليون گڏ ڏسو",
        "single_btn": "صرف چونڊيل ٻولي ڏسو",
        "answer_pre": "✅ آخري جواب:",
        "err_alpha": "اکر اجازت نه آهن — صرف انگ ۽ (+, -, ×, ÷) استعمال ڪريو.",
        "err_empty": "پهرين ڪو انگ ۽ نشان لکو، جيئن 5 × 6.",
        "err_zero": "صفر سان ورهاڱو نٿو ٿي سگهي.",
        "err_invalid": "مڪمل سوال لکو، جيئن 5 × 6 يا (4 + 6) × 2.",
        "chat_h": "💬 ميٿ دوست AI استاد",
        "chat_sub": "پنهنجو سوال، لفظي مسئلو يا پهاڙي جو طريقو پڇو!",
        "chat_ph": "سوال لکو: 25 + 14 سمجهايو يا ڪسر ڇا آهي؟",
        "chat_send": "موڪليو ➤",
        "chat_clear": "چيٽ صاف ڪريو",
        "chat_welcome": "السلام عليڪم! مان ميٿ دوست آهيان 😊\nمون کان سنڌي ۾ ڪو به رياضي جو سوال پڇو!",
        "starters": ["25 + 14 سمجهايو", "ڪسر ڇا آهي؟", "7 × 8 ڪيئن ياد ڪريون؟", "(10 + 5) × 2"],
        "learn_h": "📚 رياضي جا سبق ۽ مشق",
        "practice_h": "✍️ مشق واري ونڊو",
        "new_q": "🔄 نوان سوال",
        "prev_t": "⬅️ پوئتي",
        "next_t": "اڳتي ➡️",
        "check_btn": "چيڪ ڪريو",
        "quiz_h": "🎯 رياضي ڪوئز (وڌ ۾ وڌ نمبر: 100)",
        "submit_btn": "جمع ڪرايو",
        "play_again": "ٻيهر کيڏو",
        "footer": "پاڪستان جي ننڍن سکندڙن لاءِ پيار سان ٺاهيل | Math Dost",
    },
    "pa": {
        "tagline": "ریاضی نوں سوکھا تے مزیدار طریقے نال سکھو • Roman Urdu • سنڌي",
        "lang_sec": "Languages",
        "course_sec": "کورس دے حصے (پہلاں سکھو، فیر کوئز)",
        "tabs": ["🧮 حل کرن والا", "💬 AI استاد", "📚 سکھو تے مشق", "🎯 کوئز (100)"],
        "solver_h": "اپنا ریاضی دا سوال لکھو",
        "solver_badge": "BODMAS + AI تیار",
        "solver_ph": "جیویں 5 × 6 یا (4 + 6) × 2",
        "solver_hint": "Enter یا Solve دباؤ",
        "solve_btn": "حل کرو ✨",
        "clear_btn": "صاف کرو",
        "op_label": "جلدی نشان:",
        "compare_btn": "ساریاں 4 زباناں اکٹھیاں ویکھو",
        "single_btn": "صرف چنی ہوئی زبان ویکھو",
        "answer_pre": "✅ آخری جواب:",
        "err_alpha": "حروف اجازت نہیں نیں — صرف نمبر تے (+, -, ×, ÷) ورتو۔",
        "err_empty": "پہلاں کوئی نمبر تے نشان لکھو، جیویں 5 × 6۔",
        "err_zero": "صفر نال ونڈ نہیں ہو سکدی۔",
        "err_invalid": "پورا سوال لکھو، جیویں 5 × 6 یا (4 + 6) × 2۔",
        "chat_h": "💬 میتھ دوست AI استاد",
        "chat_sub": "اپنا سوال، لفظی مسئلہ یا پہاڑے دی ٹرک پچھو!",
        "chat_ph": "سوال لکھو: 25 + 14 سمجھاؤ یا کسر کی ہوندی اے؟",
        "chat_send": "بھیجو ➤",
        "chat_clear": "چیٹ صاف کرو",
        "chat_welcome": "السلام علیکم! میں میتھ دوست ہاں 😊\nمینوں پنجابی چ کوئی وی ریاضی دا سوال پچھو!",
        "starters": ["25 + 14 سمجھاؤ", "کسر کی ہوندی اے؟", "7 × 8 کیویں یاد کریئے؟", "(10 + 5) × 2"],
        "learn_h": "📚 ریاضی دے سبق تے مشق",
        "practice_h": "✍️ مشق دی کھڑکی",
        "new_q": "🔄 نویں سوال",
        "prev_t": "⬅️ پچھلا",
        "next_t": "اگلا ➡️",
        "check_btn": "چیک کرو",
        "quiz_h": "🎯 ریاضی کوئز (کل نمبر: 100)",
        "submit_btn": "جمع کرو",
        "play_again": "فیر کھیڈو",
        "footer": "پاکستان دے بچیاں لئی پیار نال بنایا گیا | Math Dost",
    },
    "en": {
        "tagline": "Make Math easy and fun! • Roman Urdu • سنڌي • پنجابی",
        "lang_sec": "Languages",
        "course_sec": "Course Sections (Learn First, Then Quiz)",
        "tabs": ["🧮 Solver", "💬 AI Tutor", "📚 Learn & Practice", "🎯 Quiz (100)"],
        "solver_h": "Type your Math question",
        "solver_badge": "BODMAS + AI Ready",
        "solver_ph": "E.g. 5 × 6 or (4 + 6) × 2",
        "solver_hint": "Press Enter or click Solve",
        "solve_btn": "Solve ✨",
        "clear_btn": "Clear",
        "op_label": "Quick Signs:",
        "compare_btn": "Compare All (4 Languages)",
        "single_btn": "Show Only Selected Language",
        "answer_pre": "✅ Final Answer:",
        "err_alpha": "Letters are not allowed — use numbers and (+, -, ×, ÷) only.",
        "err_empty": "Please enter numbers and a sign first, e.g., 5 × 6.",
        "err_zero": "Division by zero is not allowed.",
        "err_invalid": "Enter a complete expression like 5 × 6 or (4 + 6) × 2.",
        "chat_h": "💬 Math Dost AI Tutor",
        "chat_sub": "Ask a math question, word problem, or times-table trick!",
        "chat_ph": "Type a question: Explain 25 + 14 or What is a fraction?",
        "chat_send": "Send ➤",
        "chat_clear": "Clear Chat",
        "chat_welcome": "Hello! I'm Math Dost 😊\nAsk me any arithmetic problem, word problem, or table trick!",
        "starters": ["Explain 25 + 14", "What is a fraction?", "How to memorize 7 × 8?", "(10 + 5) × 2"],
        "learn_h": "📚 Learn & Practice Maths Topics",
        "practice_h": "✍️ Practice Window",
        "new_q": "🔄 New Questions",
        "prev_t": "⬅️ Previous",
        "next_t": "Next ➡️",
        "check_btn": "Check",
        "quiz_h": "🎯 Maths Quiz (Max Score: 100)",
        "submit_btn": "Submit",
        "play_again": "Play Again",
        "footer": "Made with 💖 for young learners across Pakistan | Math Dost",
    },
}

TOPIC_LESSONS: dict[str, dict[str, dict[str, str]]] = {
    "addition": {
        "title": {"roman_ur": "➕ Addition", "sd": "➕ جوڙ", "pa": "➕ جوڑ", "en": "➕ Addition"},
        "body": {
            "roman_ur": "Addition ka matlab numbers ko jama karna hai.\nExample: 2 + 5 = 7",
            "sd": "جوڙ جو مطلب انگن کي گڏ ڪرڻ آهي.\nمثال: \u20662 + 5 = 7\u2069",
            "pa": "جوڑ دا مطلب نمبراں نوں اکٹھا کرنا اے۔\nمثال: \u20662 + 5 = 7\u2069",
            "en": "Addition means combining numbers.\nExample: 2 + 5 = 7",
        },
    },
    "subtraction": {
        "title": {"roman_ur": "➖ Subtraction", "sd": "➖ گهٽائڻ", "pa": "➖ گھٹاو", "en": "➖ Subtraction"},
        "body": {
            "roman_ur": "Subtraction ka matlab baray number mein se chhota kam karna hai.\nExample: 9 - 4 = 5",
            "sd": "گهٽائڻ جو مطلب هڪ انگ مان ٻيو ڪڍڻ آهي.\nمثال: \u20669 - 4 = 5\u2069",
            "pa": "گھٹاو دا مطلب وڈے چوں چھوٹا کڈھنا اے۔\nمثال: \u20669 - 4 = 5\u2069",
            "en": "Subtraction means taking one number away from another.\nExample: 9 - 4 = 5",
        },
    },
    "multiplication": {
        "title": {"roman_ur": "✖ Multiply", "sd": "✖ ضرب", "pa": "✖ ضرب", "en": "✖ Multiply"},
        "body": {
            "roman_ur": "Zarb ka matlab aik number ko baar baar jama karna hai.\nExample: 3 × 4 = 12",
            "sd": "ضرب جو مطلب بار بار جوڙڻ آهي.\nمثال: \u20663 × 4 = 12\u2069",
            "pa": "ضرب دا مطلب بار بار جوڑنا اے۔\nمثال: \u20663 × 4 = 12\u2069",
            "en": "Multiplication is repeated addition.\nExample: 3 × 4 = 12",
        },
    },
    "division": {
        "title": {"roman_ur": "➗ Divide", "sd": "➗ ورهاڱو", "pa": "➗ ونڈ", "en": "➗ Divide"},
        "body": {
            "roman_ur": "Division ka matlab barabar hisson mein baantna hai.\nExample: 12 ÷ 3 = 4",
            "sd": "ورهاڱي جو مطلب برابر حصن ۾ ورهائڻ آهي.\nمثال: \u206612 ÷ 3 = 4\u2069",
            "pa": "ونڈ دا مطلب برابر حصیاں چ ونڈنا اے۔\nمثال: \u206612 ÷ 3 = 4\u2069",
            "en": "Division means sharing equally.\nExample: 12 ÷ 3 = 4",
        },
    },
    "tables": {"title": {"roman_ur": "🔢 Tables", "sd": "🔢 پهاڙا", "pa": "🔢 پہاڑے", "en": "🔢 Tables"}, "body": {}},
    "fractions": {
        "title": {"roman_ur": "🍕 Fractions", "sd": "🍕 ڪسر", "pa": "🍕 کسر", "en": "🍕 Fractions"},
        "body": {
            "roman_ur": "1/2 ka matlab 2 barabar hisson mein se 1 hissa.\nExample: 10 ka 1/2 = 5",
            "sd": "\u20661/2\u2069 جو مطلب اڌ آهي.\nمثال: \u206610\u2069 جو \u20661/2 = 5\u2069",
            "pa": "\u20661/2\u2069 دا مطلب ادھا اے۔\nمثال: \u206610\u2069 دا \u20661/2 = 5\u2069",
            "en": "1/2 means 1 of 2 equal parts.\nExample: 1/2 of 10 = 5",
        },
    },
}

QUIZ_BANKS: dict[str, list[tuple[str, int]]] = {
    "addition": [
        ("5 + 3", 8), ("7 + 6", 13), ("9 + 8", 17), ("12 + 5", 17), ("14 + 9", 23),
        ("18 + 7", 25), ("21 + 6", 27), ("15 + 15", 30), ("24 + 8", 32), ("11 + 19", 30),
    ],
    "subtraction": [
        ("10 - 4", 6), ("15 - 8", 7), ("18 - 9", 9), ("20 - 7", 13), ("25 - 10", 15),
        ("30 - 12", 18), ("16 - 5", 11), ("22 - 8", 14), ("40 - 15", 25), ("19 - 6", 13),
    ],
    "multiplication": [
        ("2 × 5", 10), ("4 × 4", 16), ("3 × 6", 18), ("5 × 5", 25), ("6 × 7", 42),
        ("8 × 3", 24), ("9 × 2", 18), ("7 × 4", 28), ("10 × 6", 60), ("5 × 9", 45),
    ],
    "division": [
        ("12 ÷ 3", 4), ("20 ÷ 5", 4), ("18 ÷ 6", 3), ("16 ÷ 4", 4), ("24 ÷ 8", 3),
        ("30 ÷ 5", 6), ("21 ÷ 7", 3), ("36 ÷ 6", 6), ("40 ÷ 8", 5), ("28 ÷ 4", 7),
    ],
}


# ---------------------------------------------------------
# 2. Safe Recursive-Descent BODMAS Parser
# ---------------------------------------------------------
def sanitize_math(text: str) -> str:
    return re.sub(r"[^0-9+\-−×÷*/().\s]", "", text or "")


def normalize_expr(raw: str) -> str:
    return (raw or "").replace("×", "*").replace("÷", "/").replace("−", "-").strip()


class Parser:
    def __init__(self, expr: str) -> None:
        self.tokens = self._tokenize(expr)
        self.pos = 0

    @staticmethod
    def _tokenize(expr: str) -> list[tuple[str, Any]]:
        tokens: list[tuple[str, Any]] = []
        i, n = 0, len(expr)
        while i < n:
            ch = expr[i]
            if ch.isspace():
                i += 1
                continue
            if ch.isdigit() or ch == ".":
                start = i
                dots = 0
                while i < n and (expr[i].isdigit() or expr[i] == "."):
                    if expr[i] == ".":
                        dots += 1
                    if dots > 1:
                        raise ValueError("Decimal")
                    i += 1
                num_str = expr[start:i]
                if num_str == ".":
                    raise ValueError("Decimal")
                tokens.append(("num", float(num_str)))
                continue
            if ch in "+-*/()":
                tokens.append(("op", ch))
                i += 1
                continue
            raise ValueError("Token")
        return tokens

    def _peek(self) -> tuple[str, Any] | None:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def _consume(self) -> tuple[str, Any]:
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def parse(self) -> float:
        if not self.tokens:
            raise ValueError("Invalid")
        val = self._expr()
        if self.pos != len(self.tokens) or not math.isfinite(val):
            raise ValueError("Trailing")
        return round(val * 1e10) / 1e10

    def _expr(self) -> float:
        val = self._term()
        while (tok := self._peek()) and tok[1] in ("+", "-"):
            op = self._consume()[1]
            right = self._term()
            val = val + right if op == "+" else val - right
        return val

    def _term(self) -> float:
        val = self._factor()
        while (tok := self._peek()) and tok[1] in ("*", "/"):
            op = self._consume()[1]
            right = self._factor()
            if op == "/" and right == 0:
                raise ZeroDivisionError("Zero")
            val = val * right if op == "*" else val / right
        return val

    def _factor(self) -> float:
        tok = self._peek()
        if not tok:
            raise ValueError("End")
        if tok[1] == "+":
            self._consume()
            return self._factor()
        if tok[1] == "-":
            self._consume()
            return -self._factor()
        if tok[1] == "(":
            self._consume()
            val = self._expr()
            closing = self._peek()
            if not closing or closing[1] != ")":
                raise ValueError("Paren")
            self._consume()
            return val
        if tok[0] == "num":
            self._consume()
            return float(tok[1])
        raise ValueError("Factor")


def evaluate_math(raw: str) -> float | int:
    expr = normalize_expr(raw)
    if not expr or not re.fullmatch(r"[0-9+\-*/().\s]+", expr):
        raise ValueError("Invalid")
    val = Parser(expr).parse()
    return int(val) if val.is_integer() else val


def build_steps(raw: str, answer: float | int) -> dict[str, str]:
    norm = normalize_expr(raw)
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)\s*([+\-*/])\s*(-?\d+(?:\.\d+)?)", norm)
    if not m:
        return {
            "roman_ur": f"1. Sawal: {raw}\n2. BODMAS ke mutabiq hisaab kiya.\n3. Jawab: {answer} 🎉",
            "sd": f"1. سوال: \u2066{raw}\u2069\n2. ترتيب مطابق حساب.\n3. جواب: \u2066{answer}\u2069 🎉",
            "pa": f"1. سوال: \u2066{raw}\u2069\n2. ترتیب نال حساب۔\n3. جواب: \u2066{answer}\u2069 🎉",
            "en": f"1. Expression: {raw}\n2. Evaluated using BODMAS.\n3. Answer: {answer} 🎉",
        }
    a, op, b = m.groups()
    iso_a, iso_b, iso_ans = f"\u2066{a}\u2069", f"\u2066{b}\u2069", f"\u2066{answer}\u2069"
    templates = {
        "+": {
            "roman_ur": f"1. Pehla number {a}, beech mein (+), doosra {b}.\n2. Dono ko jama kiya.\n3. Jawab: {answer} 🎉",
            "sd": f"1. پهريون {iso_a}، وچ ۾ (+)، ٻيو {iso_b}.\n2. گڏ ڪيو ويو.\n3. جواب: {iso_ans} 🎉",
            "pa": f"1. پہلا {iso_a}، وچ (+)، دوجا {iso_b}۔\n2. اکٹھا کیتا۔\n3. جواب: {iso_ans} 🎉",
            "en": f"1. First {a}, operator (+), second {b}.\n2. Add them together.\n3. Answer: {answer} 🎉",
        },
        "-": {
            "roman_ur": f"1. Pehla number {a}, beech mein (-), doosra {b}.\n2. {a} mein se {b} kam kiya.\n3. Jawab: {answer} 🎉",
            "sd": f"1. پهريون {iso_a}، وچ ۾ (-)، ٻيو {iso_b}.\n2. گهٽايو ويو.\n3. جواب: {iso_ans} 🎉",
            "pa": f"1. پہلا {iso_a}، وچ (-)، دوجا {iso_b}۔\n2. گھٹایا گیا۔\n3. جواب: {iso_ans} 🎉",
            "en": f"1. First {a}, operator (-), second {b}.\n2. Subtract {b} from {a}.\n3. Answer: {answer} 🎉",
        },
        "*": {
            "roman_ur": f"1. Pehla {a}, beech mein (×), doosra {b}.\n2. {a} ko {b} baar jama kiya.\n3. Jawab: {answer} 🎉",
            "sd": f"1. پهريون {iso_a}، وچ ۾ (×)، ٻيو {iso_b}.\n2. ضرب ڏني وئي.\n3. جواب: {iso_ans} 🎉",
            "pa": f"1. پہلا {iso_a}، وچ (×)، دوجا {iso_b}۔\n2. ضرب دتی۔\n3. جواب: {iso_ans} 🎉",
            "en": f"1. First {a}, operator (×), second {b}.\n2. Add {a} {b} times.\n3. Answer: {answer} 🎉",
        },
        "/": {
            "roman_ur": f"1. Pehla {a}, beech mein (÷), doosra {b}.\n2. {a} ko {b} barabar hisson mein baanta.\n3. Jawab: {answer} 🎉",
            "sd": f"1. پهريون {iso_a}، وچ ۾ (÷)، ٻيو {iso_b}.\n2. برابر حصن ۾ ورهايو.\n3. جواب: {iso_ans} 🎉",
            "pa": f"1. پہلا {iso_a}، وچ (÷)، دوجا {iso_b}۔\n2. برابر ونڈیا۔\n3. جواب: {iso_ans} 🎉",
            "en": f"1. First {a}, operator (÷), second {b}.\n2. Split {a} into {b} equal parts.\n3. Answer: {answer} 🎉",
        },
    }
    return templates[op]


# ---------------------------------------------------------
# 3. Practice Generator & AI Helper
# ---------------------------------------------------------
def gen_practice(topic: str, table_n: int, lang: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    while len(items) < 3:
        if topic == "addition":
            a, b = random.randint(2, 25), random.randint(2, 20)
            q, ans = f"{a} + {b}", a + b
        elif topic == "subtraction":
            b = random.randint(2, 15)
            a = random.randint(b + 2, 35)
            q, ans = f"{a} - {b}", a - b
        elif topic == "multiplication":
            a, b = random.randint(2, 10), random.randint(2, 10)
            q, ans = f"{a} × {b}", a * b
        elif topic == "division":
            b, ans = random.randint(2, 9), random.randint(2, 10)
            a = b * ans
            q = f"{a} ÷ {b}"
        elif topic == "tables":
            m = random.randint(1, 10)
            q, ans = f"{table_n} × {m}", table_n * m
        else:
            denom = random.choice([2, 4])
            ans = random.randint(2, 9)
            whole = ans * denom
            q = f"{whole} ka 1/{denom}" if lang == "roman_ur" else f"1/{denom} of {whole}"
        if q not in seen:
            seen.add(q)
            items.append({"q": q, "ans": ans, "exp": f"{q} = {ans}"})
    return items


def call_ai(messages: list[dict[str, str]], lang: str) -> str | None:
    endpoint = _get_secret("AI_API_URL", "https://api.groq.com/openai/v1/chat/completions")
    api_key = _get_secret("AI_API_KEY", "")
    model_id = _get_secret("AI_MODEL", "llama-3.3-70b-versatile")
    if not endpoint or not api_key or not model_id:
        st.session_state["ai_debug"] = "AI config missing (URL, KEY, ya MODEL)."
        return None
    rules = {
        "roman_ur": "Reply in simple Roman Urdu.",
        "sd": "Reply in simple Sindhi script.",
        "pa": "Reply in simple Pakistani Punjabi Shahmukhi.",
        "en": "Reply in simple English.",
    }
    sys_msg = f"You are Math Dost, a friendly math tutor for kids. {rules[lang]}"
    formatted_msgs = [
        {"role": m["role"], "content": str(m.get("content", m.get("text", "")))}
        for m in messages[-8:]
        if m.get("role") in ("user", "assistant", "system")
    ]
    try:
        resp = requests.post(
            endpoint,
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"},
            json={
                "model": model_id,
                "temperature": 0.3,
                "messages": [{"role": "system", "content": sys_msg}, *formatted_msgs],
            },
            timeout=15,
        )
        if resp.status_code >= 400:
            st.session_state["ai_debug"] = f"AI HTTP {resp.status_code}: {resp.text[:180]}"
            return None
        st.session_state["ai_debug"] = ""
        return resp.json()["choices"][0]["message"]["content"].strip()
    except Exception as exc:
        st.session_state["ai_debug"] = f"AI error ({type(exc).__name__}): {exc}"
        return None


def offline_chat_reply(text: str, lang: str) -> str:
    low = text.lower()
    if any(k in low for k in ("yaad", "trick", "table", "pahara", "یاد", "پہاڑ")):
        return "7 × 8 = 56 yaad rakhne ke liye 5-6-7-8 pattern dekhein! Learn tab mein Tables (2–10) khol kar mashq karein."
    m = re.search(r"[\d().]+(?:\s*[+\-−×÷*/]\s*[\d().]+)+", text)
    if m:
        try:
            ans = evaluate_math(m.group(0))
            return f"Jawab: {m.group(0)} = {ans}\n" + build_steps(m.group(0), ans)[lang]
        except ZeroDivisionError:
            return STRINGS[lang]["err_zero"]
        except Exception:
            pass
    if any(k in low for k in ("fraction", "کسر", "ڪسر")):
        return TOPIC_LESSONS["fractions"]["body"][lang]
    return STRINGS[lang]["chat_welcome"]


# ---------------------------------------------------------
# 4. Session State & Explicit Callbacks
# ---------------------------------------------------------
defaults: dict[str, Any] = {
    "lang": "roman_ur",
    "active_tab": "solver",
    "compare_all": False,
    "solver_input": "",
    "solver_alert": "",
    "last_solved": None,
    "chat_msgs": [],
    "chat_input": "",
    "ai_debug": "",
    "topic": "addition",
    "table_n": 2,
    "practice_items": [],
    "practice_feedback": {},
    "quiz_cat": "all",
    "quiz_index": 0,
    "quiz_score": 0,
    "quiz_feedback": "",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

if not st.session_state.chat_msgs:
    st.session_state.chat_msgs = [{"role": "assistant", "text": STRINGS[st.session_state.lang]["chat_welcome"]}]

if not st.session_state.practice_items:
    st.session_state.practice_items = gen_practice(st.session_state.topic, st.session_state.table_n, st.session_state.lang)


def _solve_expr(raw: str) -> None:
    lang_code = st.session_state.lang
    s_loc = STRINGS[lang_code]
    cleaned_allowed = sanitize_math(raw)
    if raw != cleaned_allowed:
        st.session_state.solver_alert = s_loc["err_alpha"]
        st.session_state.solver_input = cleaned_allowed
        st.session_state.last_solved = None
        return
    expr = raw.strip()
    if not expr:
        st.session_state.solver_alert = s_loc["err_empty"]
        st.session_state.last_solved = None
        return
    try:
        ans = evaluate_math(expr)
        st.session_state.solver_alert = ""
        st.session_state.last_solved = {"raw": expr, "ans": ans, "steps": build_steps(expr, ans)}
    except ZeroDivisionError:
        st.session_state.solver_alert = s_loc["err_zero"]
        st.session_state.last_solved = None
    except Exception:
        st.session_state.solver_alert = s_loc["err_invalid"]
        st.session_state.last_solved = None


def on_solve_click() -> None:
    _solve_expr(st.session_state.solver_input)


def on_clear_click() -> None:
    st.session_state.solver_input = ""
    st.session_state.solver_alert = ""
    st.session_state.last_solved = None


def on_append_op(op: str) -> None:
    cur = st.session_state.solver_input.rstrip()
    st.session_state.solver_input = f"{cur} {op}".strip() if cur else op
    st.session_state.solver_alert = ""
    st.session_state.last_solved = None


def on_preset_click(expr: str) -> None:
    st.session_state.solver_input = expr
    st.session_state.solver_alert = ""
    st.session_state.last_solved = None


def _send_chat(query: str) -> None:
    q = query.strip()
    if not q:
        return
    lang_code = st.session_state.lang
    st.session_state.chat_msgs.append({"role": "user", "text": q})
    reply = call_ai(st.session_state.chat_msgs, lang_code) or offline_chat_reply(q, lang_code)
    st.session_state.chat_msgs.append({"role": "assistant", "text": reply})


def on_chat_send() -> None:
    q = st.session_state.chat_input
    st.session_state.chat_input = ""
    _send_chat(q)


def on_chat_clear() -> None:
    st.session_state.chat_msgs = [{"role": "assistant", "text": STRINGS[st.session_state.lang]["chat_welcome"]}]
    st.session_state.chat_input = ""
    st.session_state.ai_debug = ""


# ---------------------------------------------------------
# 5. Separated Frame UI/UX Styling
# ---------------------------------------------------------
st.markdown(
    """
    <style>
        .stApp {
            background: radial-gradient(circle at top left, #fff0e3 0%, #f5ebff 48%, #e9f2ff 100%);
            color: #26183d;
        }
        .block-container {
            max-width: 1000px;
            padding-top: 1.1rem;
            padding-bottom: 2.6rem;
        }
        .md-header {
            background: linear-gradient(125deg, #5b6bff 0%, #a44cff 52%, #ff579f 100%);
            color: #fff;
            padding: 30px 24px;
            border-radius: 28px;
            text-align: center;
            box-shadow: 0 18px 36px rgba(91, 56, 214, 0.24), inset 0 1px 0 rgba(255,255,255,0.35);
            margin-bottom: 18px;
            border: 2px solid rgba(255, 255, 255, 0.45);
        }
        .md-zone-label {
            display: flex;
            align-items: center;
            gap: 8px;
            font-size: 0.9rem;
            font-weight: 800;
            color: #4f357a;
            margin: 14px 0 8px 4px;
            letter-spacing: 0.2px;
        }
        .md-zone-pill {
            background: #efe6ff;
            color: #5b2ce6;
            border: 1px solid #d7c4ff;
            border-radius: 999px;
            padding: 2px 10px;
            font-size: 0.78rem;
        }
        .md-section-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
            margin-bottom: 10px;
        }
        .md-badge {
            background: linear-gradient(135deg, #efe7ff, #ffe8f4);
            color: #5b2ce6;
            padding: 6px 14px;
            border-radius: 999px;
            font-weight: 800;
            font-size: 0.84rem;
            border: 1px solid #d9c8ff;
        }
        .md-mini-hint {
            font-size: 0.8rem;
            color: #6b5888;
            font-weight: 600;
            margin: 4px 0 10px 4px;
        }
        .md-banner {
            background: linear-gradient(120deg, #fff8dc 0%, #f3ebff 55%, #ffe9f5 100%);
            border: 2px solid #e3d2ff;
            padding: 16px 22px;
            border-radius: 20px;
            font-weight: 800;
            font-size: 1.2rem;
            margin: 14px 0;
            color: #26183d;
            box-shadow: 0 8px 20px rgba(91, 56, 214, 0.08);
        }
        .md-card {
            background: #ffffff;
            border: 1.5px solid #dfd0ff;
            border-radius: 20px;
            padding: 18px 20px;
            margin-bottom: 12px;
            box-shadow: 0 10px 24px rgba(46, 29, 71, 0.07);
        }
        .md-rtl {
            direction: rtl;
            text-align: right;
            font-family: "Noto Naskh Arabic", Tahoma, sans-serif;
            line-height: 1.95;
        }
        .md-footer {
            text-align: center;
            color: #5d4b78;
            margin-top: 28px;
            font-weight: 700;
            font-size: 0.92rem;
        }

        /* Input Styling */
        div[data-testid="stTextInput"] input {
            border-radius: 16px !important;
            border: 2px solid #d5c3ff !important;
            background: #ffffff !important;
            color: #26183d !important;
            font-size: 1.05rem !important;
            font-weight: 600 !important;
            padding: 0.65rem 1rem !important;
        }
        div[data-testid="stTextInput"] input:focus {
            border-color: #6d3dff !important;
            box-shadow: 0 0 0 3px rgba(109, 61, 255, 0.16) !important;
        }

        /* Tactile Kids Buttons */
        .stButton > button {
            border-radius: 16px !important;
            font-weight: 800 !important;
            border: 1.5px solid #d5c3ff !important;
            background: #ffffff !important;
            color: #26183d !important;
            padding: 0.56rem 0.5rem !important;
            font-size: 0.93rem !important;
            min-height: 46px !important;
            white-space: nowrap !important;
            box-shadow: 0 4px 0 #d5c3ff !important;
            transition: transform 0.1s ease, box-shadow 0.1s ease, background 0.15s ease !important;
        }
        .stButton > button:hover {
            background: #6d3dff !important;
            color: #ffffff !important;
            border-color: #592ae6 !important;
            box-shadow: 0 4px 0 #4218bd !important;
            transform: translateY(-1px);
        }
        .stButton > button:active {
            transform: translateY(2px);
            box-shadow: 0 1px 0 #4218bd !important;
        }
        .stButton > button[kind="primary"] {
            background: linear-gradient(180deg, #ffe066 0%, #ffc82c 100%) !important;
            color: #26183d !important;
            border-color: #e6ad10 !important;
            box-shadow: 0 4px 0 #c99200 !important;
        }
        .stButton > button[kind="primary"]:hover {
            background: linear-gradient(180deg, #ffd633 0%, #ffb900 100%) !important;
            color: #26183d !important;
        }
        .stButton > button[kind="primary"]:active {
            transform: translateY(2px);
            box-shadow: 0 1px 0 #c99200 !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

lang = st.session_state.lang
s = STRINGS[lang]
meta = LANG_META[lang]

# Header (100% Full Width)
st.markdown(
    f'<div class="md-header"><div style="font-size:34px;letter-spacing:8px;">🧮 🌈 ✨</div>'
    f'<h1 style="margin:4px 0 0;font-size:2.15rem;font-weight:900;">Math Dost - AI Maths Tutor</h1>'
    f'<p style="margin:8px 0 0;opacity:0.98;font-size:1.04rem;font-weight:600;">{s["tagline"]}</p></div>',
    unsafe_allow_html=True,
)

# Zone 1: Language Selector (Left-aligned label + localized word)
st.markdown(
    f'<div class="md-zone-label">🌐 {s["lang_sec"]} <span class="md-zone-pill">{meta["lang_word"]}</span></div>',
    unsafe_allow_html=True,
)
with st.container(border=True):
    lang_cols = st.columns(4)
    for idx, (code, lmeta) in enumerate(LANG_META.items()):
        l_type = "primary" if lang == code else "secondary"
        if lang_cols[idx].button(lmeta["label"], key=f"lang_{code}", type=l_type, use_container_width=True):
            if code != lang:
                st.session_state.lang = code
                st.session_state.practice_items = gen_practice(st.session_state.topic, st.session_state.table_n, code)
                st.session_state.practice_feedback = {}
                st.rerun()

# Zone 2: Course Navigation Bar (Visually Separated from Languages)
st.markdown(
    f'<div class="md-zone-label">🧭 {s["course_sec"]}</div>',
    unsafe_allow_html=True,
)
nav_specs = [
    ("solver", s["tabs"][0]),
    ("chat", s["tabs"][1]),
    ("learn", s["tabs"][2]),
    ("quiz", s["tabs"][3]),
]
nav_cols = st.columns(4)
for idx, (tab_key, tab_lbl) in enumerate(nav_specs):
    n_type = "primary" if st.session_state.active_tab == tab_key else "secondary"
    if nav_cols[idx].button(tab_lbl, key=f"nav_{tab_key}", type=n_type, use_container_width=True):
        st.session_state.active_tab = tab_key
        st.rerun()

active_tab = st.session_state.active_tab

# ---------------- TAB 1: SOLVER ----------------
if active_tab == "solver":
    with st.container(border=True):
        st.markdown(
            f'<div class="md-section-head"><h3 style="margin:0;color:#5b2ce6;font-weight:800;">{s["solver_h"]}</h3>'
            f'<span class="md-badge">{s["solver_badge"]}</span></div>',
            unsafe_allow_html=True,
        )

        col_in, col_s, col_c = st.columns([6, 1.45, 1.2])
        with col_in:
            st.text_input(
                "Math Input",
                key="solver_input",
                placeholder=s["solver_ph"],
                label_visibility="collapsed",
                on_change=on_solve_click,
            )
        with col_s:
            st.button(s["solve_btn"], type="primary", use_container_width=True, on_click=on_solve_click)
        with col_c:
            st.button(s["clear_btn"], use_container_width=True, on_click=on_clear_click)

        st.markdown(f'<div class="md-mini-hint">💡 {s["solver_hint"]}</div>', unsafe_allow_html=True)

        st.caption(s["op_label"])
        op_cols = st.columns(6)
        for idx, op in enumerate(["+", "−", "×", "÷", "(", ")"]):
            op_cols[idx].button(op, key=f"op_{op}", use_container_width=True, on_click=on_append_op, args=(op,))

        pre_cols = st.columns(5)
        for idx, expr in enumerate(["25 + 14", "50 - 18", "20 × 5", "24 ÷ 4", "(4 + 6) × 2"]):
            pre_cols[idx].button(expr, key=f"pre_{idx}", use_container_width=True, on_click=on_preset_click, args=(expr,))

        if st.session_state.solver_alert:
            st.error(st.session_state.solver_alert)

        if st.session_state.last_solved:
            ls = st.session_state.last_solved
            st.markdown(f'<div class="md-banner">{s["answer_pre"]} \u2066{ls["raw"]} = {ls["ans"]}\u2069</div>', unsafe_allow_html=True)
            if st.button(s["single_btn"] if st.session_state.compare_all else s["compare_btn"]):
                st.session_state.compare_all = not st.session_state.compare_all
                st.rerun()

            langs_to_show = list(LANG_META.keys()) if st.session_state.compare_all else [lang]
            grid_cols = st.columns(2 if st.session_state.compare_all else 1)
            for idx, code in enumerate(langs_to_show):
                rtl_cls = "md-rtl" if LANG_META[code]["rtl"] else ""
                with grid_cols[idx % len(grid_cols)]:
                    st.markdown(
                        f'<div class="md-card {rtl_cls}"><strong>{LANG_META[code]["heading"]}</strong><br>{ls["steps"][code].replace(chr(10), "<br>")}</div>',
                        unsafe_allow_html=True,
                    )

            ai_note = call_ai([{"role": "user", "content": f"Explain {ls['raw']} = {ls['ans']} briefly."}], lang)
            if ai_note:
                st.info(ai_note)
            elif st.session_state.get("ai_debug"):
                st.caption(f"Debug: {st.session_state['ai_debug']}")

# ---------------- TAB 2: AI TUTOR CHAT ----------------
elif active_tab == "chat":
    with st.container(border=True):
        st.subheader(s["chat_h"])
        st.caption(s["chat_sub"])

        if st.session_state.get("ai_debug"):
            st.warning(f"Debug: {st.session_state['ai_debug']}")

        st_cols = st.columns(4)
        for idx, prompt in enumerate(s["starters"]):
            if st_cols[idx].button(prompt, key=f"st_{idx}", use_container_width=True):
                _send_chat(prompt)
                st.rerun()

        for msg in st.session_state.chat_msgs:
            with st.chat_message(msg["role"]):
                st.write(msg["text"])

        c_in, c_btn, c_clr = st.columns([6, 1.4, 1.4])
        with c_in:
            st.text_input(
                "Chat Input",
                key="chat_input",
                placeholder=s["chat_ph"],
                label_visibility="collapsed",
                on_change=on_chat_send,
            )
        with c_btn:
            st.button(s["chat_send"], type="primary", use_container_width=True, on_click=on_chat_send)
        with c_clr:
            st.button(s["chat_clear"], use_container_width=True, on_click=on_chat_clear)

# ---------------- TAB 3: LEARN & PRACTICE ----------------
elif active_tab == "learn":
    with st.container(border=True):
        st.subheader(s["learn_h"])
        topic_keys = ["addition", "subtraction", "multiplication", "division", "tables", "fractions"]
        for row_keys in (topic_keys[:3], topic_keys[3:]):
            t_cols = st.columns(3)
            for idx, key in enumerate(row_keys):
                btn_type = "primary" if st.session_state.topic == key else "secondary"
                if t_cols[idx].button(
                    TOPIC_LESSONS[key]["title"][lang],
                    key=f"top_{key}",
                    type=btn_type,
                    use_container_width=True,
                ):
                    st.session_state.topic = key
                    st.session_state.practice_items = gen_practice(key, st.session_state.table_n, lang)
                    st.session_state.practice_feedback = {}
                    st.rerun()

        left, right = st.columns(2)
        with left:
            rtl_cls = "md-rtl" if meta["rtl"] else ""
            if st.session_state.topic == "tables":
                n = st.session_state.table_n
                nav1, nav2, nav3 = st.columns([1.3, 1.4, 1.3])
                if nav1.button(s["prev_t"], disabled=n <= 2, use_container_width=True):
                    st.session_state.table_n = max(2, n - 1)
                    st.session_state.practice_items = gen_practice("tables", st.session_state.table_n, lang)
                    st.session_state.practice_feedback = {}
                    st.rerun()
                nav2.markdown(
                    f"<div style='text-align:center;font-weight:800;padding-top:10px;'>Table of {n}</div>",
                    unsafe_allow_html=True,
                )
                if nav3.button(s["next_t"], disabled=n >= 10, use_container_width=True):
                    st.session_state.table_n = min(10, n + 1)
                    st.session_state.practice_items = gen_practice("tables", st.session_state.table_n, lang)
                    st.session_state.practice_feedback = {}
                    st.rerun()

                row1 = st.columns(5)
                row2 = st.columns(4)
                for idx, tv in enumerate(range(2, 11)):
                    col = row1[idx] if idx < 5 else row2[idx - 5]
                    j_type = "primary" if st.session_state.table_n == tv else "secondary"
                    if col.button(str(tv), key=f"tbl_{tv}", type=j_type, use_container_width=True):
                        st.session_state.table_n = tv
                        st.session_state.practice_items = gen_practice("tables", tv, lang)
                        st.session_state.practice_feedback = {}
                        st.rerun()

                lines = "<br>".join(
                    f"{st.session_state.table_n} × {i} = {st.session_state.table_n * i}" for i in range(1, 11)
                )
                st.markdown(f'<div class="md-card {rtl_cls}">{lines}</div>', unsafe_allow_html=True)
            else:
                tdata = TOPIC_LESSONS[st.session_state.topic]
                st.markdown(
                    f'<div class="md-card {rtl_cls}"><h4>{tdata["title"][lang]}</h4>'
                    f'<p>{tdata["body"][lang].replace(chr(10), "<br>")}</p></div>',
                    unsafe_allow_html=True,
                )

        with right:
            p_head, p_ref = st.columns([1.4, 1.2])
            p_head.markdown(f"**{s['practice_h']}**")
            if p_ref.button(s["new_q"], use_container_width=True):
                st.session_state.practice_items = gen_practice(st.session_state.topic, st.session_state.table_n, lang)
                st.session_state.practice_feedback = {}
                st.rerun()

            for idx, item in enumerate(st.session_state.practice_items):
                p_key = f"{st.session_state.topic}_{st.session_state.table_n}_{idx}"
                with st.container(border=True):
                    st.write(f"**Practice {idx + 1}: {item['q']} = ?**")
                    ans_in = st.number_input("Answer", step=1, key=f"p_in_{p_key}", label_visibility="collapsed")
                    if st.button(s["check_btn"], type="primary", key=f"p_chk_{p_key}"):
                        if int(ans_in) == item["ans"]:
                            st.session_state.practice_feedback[p_key] = ("ok", f"✅ Shabash! ({item['exp']})")
                        else:
                            st.session_state.practice_feedback[p_key] = ("err", f"❌ Hint: {item['exp']}")
                    fb = st.session_state.practice_feedback.get(p_key)
                    if fb:
                        if fb[0] == "ok":
                            st.success(fb[1])
                        else:
                            st.error(fb[1])

# ---------------- TAB 4: QUIZ (MAX SCORE 100) ----------------
else:
    with st.container(border=True):
        st.subheader(s["quiz_h"])
        q_cols = st.columns(5)
        cats = [
            ("all", "🌟 All (20)"),
            ("addition", "➕ Addition (10)"),
            ("subtraction", "➖ Subtraction (10)"),
            ("multiplication", "✖ Multiply (10)"),
            ("division", "➗ Divide (10)"),
        ]
        for idx, (cat_key, cat_lbl) in enumerate(cats):
            c_type = "primary" if st.session_state.quiz_cat == cat_key else "secondary"
            if q_cols[idx].button(cat_lbl, key=f"qcat_{cat_key}", type=c_type, use_container_width=True):
                st.session_state.quiz_cat = cat_key
                st.session_state.quiz_index = 0
                st.session_state.quiz_score = 0
                st.session_state.quiz_feedback = ""
                st.rerun()

        if st.session_state.quiz_cat == "all":
            bank = [x for k in ("addition", "subtraction", "multiplication", "division") for x in QUIZ_BANKS[k][:5]]
            pts = 5
        else:
            bank = QUIZ_BANKS[st.session_state.quiz_cat]
            pts = 10

        q_idx = st.session_state.quiz_index
        if q_idx >= len(bank):
            st.balloons()
            st.success(f"🎉 Quiz Completed! Total Score: {st.session_state.quiz_score} / 100")
            if st.button(s["play_again"], type="primary"):
                st.session_state.quiz_index = 0
                st.session_state.quiz_score = 0
                st.session_state.quiz_feedback = ""
                st.rerun()
        else:
            expr, correct_ans = bank[q_idx]
            st.markdown(
                f'<div class="md-banner">Question {q_idx + 1} / {len(bank)}  |  Score: {st.session_state.quiz_score} / 100 (+{pts} pts)</div>',
                unsafe_allow_html=True,
            )
            st.markdown(f"### `{expr} = ?`")
            user_ans = st.number_input("Quiz Answer", step=1, key=f"q_ans_{st.session_state.quiz_cat}_{q_idx}", label_visibility="collapsed")
            if st.button(s["submit_btn"], type="primary"):
                if int(user_ans) == correct_ans:
                    st.session_state.quiz_score += pts
                    st.session_state.quiz_feedback = f"✅ Correct! +{pts} Score"
                else:
                    st.session_state.quiz_feedback = f"❌ Correct Answer: {correct_ans}"
                st.session_state.quiz_index += 1
                st.rerun()
            if st.session_state.quiz_feedback:
                st.info(st.session_state.quiz_feedback)

st.markdown(f'<div class="md-footer">{s["footer"]}</div>', unsafe_allow_html=True)
