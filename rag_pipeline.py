import os

from dotenv import load_dotenv
from groq import Groq

import vector_store
from document_loader import load_pdfs, make_chunks
from prompt import NOT_FOUND, SYSTEM_PROMPT, build_prompt

load_dotenv()

MIN_SCORE = 0.25


def prepare(files):
    pages, errors = load_pdfs(files)
    if len(pages) == 0:
        return None, None, errors

    chunks = make_chunks(pages)
    index = vector_store.build_index(chunks)
    vector_store.save(index, chunks)
    return index, chunks, errors


def answer(question, index, chunks):
    # find similar chunks and drop the weak ones
    results = vector_store.search(index, chunks, question)
    results = [r for r in results if r["score"] >= MIN_SCORE]
    if len(results) == 0:
        return NOT_FOUND, []

    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return "GROQ_API_KEY is missing. Put it in the .env file.", []

    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        temperature=0,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_prompt(question, results)},
        ],
    )
    text = response.choices[0].message.content

    if NOT_FOUND in text:
        return text, []

    sources = []
    for r in results:
        label = r["source"] + " (page " + str(r["page"]) + ")"
        if label not in sources:
            sources.append(label)
    return text, sources
