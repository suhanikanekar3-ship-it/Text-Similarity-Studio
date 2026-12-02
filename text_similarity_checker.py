import string
class TextSimilarityChecker:

    def __init__(self):
        self.text1 = ""
        self.text2 = ""
     
    def get_text(self):
        print("\nEnter the first document:")
        self.text1 = input()

        print("\nEnter the second document:")
        self.text2 = input()

    def clean_text(self, text):

        text = text.lower()

        for character in string.punctuation:
            text = text.replace(character, "")

        words = text.split()

        return words

    def find_common_words(self, words1, words2):

        set1 = set(words1)
        set2 = set(words2)

        common_words = set1.intersection(set2)

        return common_words

    def calculate_similarity(self, words1, words2):

        set1 = set(words1)
        set2 = set(words2)

        common_words = set1.intersection(set2)
        total_words = set1.union(set2)

        if len(total_words) == 0:
            return 0

        similarity = (len(common_words) / len(total_words)) * 100

        return similarity

    def generate_report(self, words1, words2):

        set1 = set(words1)
        set2 = set(words2)

        common_words = self.find_common_words(words1, words2)

        unique1 = set1 - set2
        unique2 = set2 - set1

        similarity = self.calculate_similarity(words1, words2)

        print("\n========== COMPARISON REPORT ==========")

        print("Similarity Percentage:", round(similarity, 2), "%")

        print("\nCommon Words:")
        print(sorted(common_words))

        print("\nWords Only in Document 1:")
        print(sorted(unique1))

        print("\nWords Only in Document 2:")
        print(sorted(unique2))

        print("\nTotal Unique Words in Document 1:", len(set1))
        print("Total Unique Words in Document 2:", len(set2))

        print("=======================================")

    def compare_documents(self):

        self.get_text()

        words1 = self.clean_text(self.text1)
        words2 = self.clean_text(self.text2)

        if len(words1) == 0 or len(words2) == 0:
            print("Error: Both documents must contain text.")
            return

        self.generate_report(words1, words2)

if __name__ == "__main__":

    checker = TextSimilarityChecker()

    checker.compare_documents()

