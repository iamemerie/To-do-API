import sys

if len(sys.argv) < 2:
    print("Usage: py tools/wordcount.py <filename>")
else:
    filename = sys.argv[1]
    try:
        with open(filename, "r", encoding="utf-8") as f:
            # open the file for reading , call it f, close it auto afterwards
            text = f.read()
            # put the whole file into a string called text
    except FileNotFoundError:
        # if the file doesn't exist run this instead
        print("File not found:", filename)
    else:
        words = text.split()
        # count the number of words in the string by splitting it into a list of words
        print("Words:", len(words))
        # how many words are in the list
        counts = {}
        for word in words:
            word = word.lower()
            counts[word] = counts.get(word, 0) + 1

        top = sorted(counts.items(), key=lambda pair: pair[1], reverse=True)[:3]
        print("Most common:")
        for word, number in top:
            print(f"  {word}: {number}")



# print("Everything typed:", sys.argv)
# print("Number of items:", len(sys.argv))