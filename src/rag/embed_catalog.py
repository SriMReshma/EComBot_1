"""
embed_catalog.py - Capstone indexing entrypoint.

The production course path can swap this module for ChromaDB indexing. For the
submitted local project, retrieval reads JSON directly so this command validates
that the knowledge base exists and is parseable.
"""

from retriever import load_faq, load_products


def main() -> None:
    products = load_products()
    faq = load_faq()
    print(f"Indexed local knowledge base: {len(products)} products, {len(faq)} FAQ entries.")


if __name__ == "__main__":
    main()
