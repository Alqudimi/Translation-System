from src.main import app
from src.models.dictionary import db, DictionaryEntry
from collections import Counter

def analyze_dictionary():
    with app.app_context():
        print("🔎 بدء تحليل جدول DictionaryEntry...\n")

        # عدد الكلمات الكلي
        total_words = db.session.query(DictionaryEntry).count()
        print(f"📌 إجمالي الكلمات في القاموس: {total_words}")

        # عدد الكلمات التي تحتوي على ترجمة عربية
        translated_words = db.session.query(DictionaryEntry).filter(DictionaryEntry.arabic_translation != '').count()
        print(f"📌 عدد الكلمات المترجمة: {translated_words}")

        # عدد الكلمات التي تحتوي على نطق
        words_with_pronunciation = db.session.query(DictionaryEntry).filter(DictionaryEntry.pronunciation != None).count()
        print(f"📌 عدد الكلمات التي تحتوي على النطق: {words_with_pronunciation}")

        # توزيع الكلمات حسب الجزء من الكلام
        parts_of_speech = db.session.query(DictionaryEntry.part_of_speech).all()
        parts_counter = Counter([p[0] for p in parts_of_speech if p[0]])
        print("\n📌 توزيع الكلمات حسب الجزء من الكلام:")
        for part, count in parts_counter.most_common():
            print(f"   - {part}: {count} كلمة")

        # أعلى 10 كلمات حسب نقاط الشيوع frequency_score
        top_words = db.session.query(DictionaryEntry).order_by(DictionaryEntry.frequency_score.desc()).limit(10).all()
        print("\n📌 أعلى 10 كلمات حسب نقاط الشيوع (frequency_score):")
        for entry in top_words:
            print(f"   - {entry.english_word} ({entry.frequency_score}) -> {entry.arabic_translation}")

        # التحقق من وجود كلمات مكررة في العمود الفريد (للتحليل)
        english_words = db.session.query(DictionaryEntry.english_word).all()
        english_counter = Counter([w[0] for w in english_words])
        duplicates = [word for word, count in english_counter.items() if count > 1]
        print(f"\n📌 عدد الكلمات الإنجليزية المكررة: {len(duplicates)}")
        if duplicates:
            print("   أمثلة على الكلمات المكررة:", duplicates[:10])

        # التحقق من وجود كلمات فارغة
        empty_translations = db.session.query(DictionaryEntry).filter((DictionaryEntry.arabic_translation == '') | (DictionaryEntry.english_word == '')).count()
        print(f"\n📌 عدد الكلمات الفارغة في أي عمود: {empty_translations}")

if __name__ == "__main__":
    analyze_dictionary()
