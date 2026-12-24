# Word index

A search index for a pile of text, built on data structures written by hand. Python
already has a list and a dict. Writing them anyway is the point of the project: you cannot
choose the right structure until you know what each one costs.

```
python3 search.py          # build the index and search it
python3 -m unittest -v     # the tests
```

## The structures, and what each one is for here

| Structure | Used for | Why that one |
| --- | --- | --- |
| Dynamic array | the documents | Appending is cheap on average because the room doubles. The code counts the copies so you can see it. |
| Hash table | word to places | A lookup touches one bucket, so it does not slow down as the index grows. It doubles when buckets get long. |
| Trie | suggestions while typing | Finds every word starting with a prefix by walking the letters, instead of looking at every word. |
| Heap | the best results | Keeps the top ten with a heap of ten, instead of sorting thousands. |
| Deque | the last five searches | Adding at the front and dropping from the back both cost the same. |

## What the index can do

Find a word and rank the documents by how often it appears. Find documents holding all of
several words. Find a phrase, meaning words standing next to each other in order. Suggest
words from a prefix. List the commonest words.

Phrase search refuses common words like "the", and says so. Those words are left out of
the index to keep it small, which is a real decision with a real cost, and the error
message explains it rather than returning a quietly wrong answer.

## Tests

Forty tests. They check the awkward cases: a stored value of `None` is not the same as a
missing key, a prefix is not a word, the hash table keeps everything when it doubles,
emptying the deque leaves both ends clean, and the heap-based top ten matches a full sort.

MIT license.
