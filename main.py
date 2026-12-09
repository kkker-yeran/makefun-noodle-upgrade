import os

ENTRY = "Crack an egg in, add a spoonful of peanut butter and chili crisp — instant ramen becomes a $15 noodle-shop bowl for 50 cents."


def main():
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(ENTRY)


if __name__ == "__main__":
    main()
