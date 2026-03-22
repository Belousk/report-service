from abc import ABC, abstractmethod
import re
from core.config import settings

class Normalizer(ABC):
    @abstractmethod
    def normalize(self, word: str) -> str:
        pass

class SimpleStemNormalizer(Normalizer):
    RUSSIAN_ENDINGS = [
        'ом', 'ем', 'ой', 'ей', 'ая', 'яя', 'ое', 'ее', 'ые', 'ие',
        'ого', 'его', 'ому', 'ему', 'ым', 'им', 'ом', 'ем', 'а', 'я',
        'о', 'е', 'ы', 'и', 'у', 'ю', 'ей'
    ]

    def normalize(self, word: str) -> str:
        word = word.lower().strip()
        word = re.sub(r'[^\w\s]', '', word)
        word = re.sub(r'\d+', '', word)
        if not word:
            return None
        for ending in self.RUSSIAN_ENDINGS:
            if word.endswith(ending) and len(word) > len(ending) + 2:
                word = word[:-len(ending)]
                break
        return word

class RussianMorphNormalizer(Normalizer):
    def __init__(self):
        import pymorphy2
        self.morph = pymorphy2.MorphAnalyzer()

    def normalize(self, word: str) -> str:
        word = word.lower().strip()
        word = re.sub(r'[^\w\s]', '', word)
        word = re.sub(r'\d+', '', word)
        if not word:
            return None
        parsed = self.morph.parse(word)[0]
        return parsed.normal_form

class EnglishNormalizer(Normalizer):
    def __init__(self):
        try:
            from nltk.stem import WordNetLemmatizer
            self.lemmatizer = WordNetLemmatizer()
        except ImportError:
            raise ImportError("nltk is required for EnglishNormalizer")

    def normalize(self, word: str) -> str:
        word = word.lower().strip()
        word = re.sub(r'[^\w\s]', '', word)
        word = re.sub(r'\d+', '', word)
        if not word:
            return None
        return self.lemmatizer.lemmatize(word)
    



class NormalizerFactory:
    @staticmethod
    def get_normalizer(lang: str = settings.NORMALIZER_LANG, strategy: str = settings.NORMALIZER_STRATEGY) -> Normalizer:
        if lang == 'ru':
            if strategy == 'pymorphy2':
                return RussianMorphNormalizer()
            else:
                return SimpleStemNormalizer()
        elif lang == 'en':
            return EnglishNormalizer()
        else:
            return SimpleStemNormalizer()  # fallback