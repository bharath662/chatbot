#!/usr/bin/env python3
"""Generate and append programming-language concept and syntax Q/A rows.

Creates questions like "What is a tuple in Python?", definitions of OOP concepts,
and short syntax examples in Python and Java. Appends `--add` rows to the
specified CSV (`faq_dataset.csv` by default).
"""
import argparse
import csv
from pathlib import Path


PY_CONCEPTS = [
    ("tuple", "An immutable ordered collection of items in Python. Created with parentheses, e.g., (1, 2, 3)."),
    ("list", "A mutable ordered collection in Python. Created with brackets, e.g., [1, 2, 3]."),
    ("set", "An unordered collection of unique items in Python. Created with set() or {1,2,3}.") ,
    ("dict", "A mapping of keys to values in Python. Created with {'k': 'v'} or dict()."),
    ("comprehension", "A concise way to create lists, sets, or dicts from iterables, e.g., [x*x for x in range(5)]."),
    ("lambda", "An anonymous inline function in Python defined with the lambda keyword, e.g., lambda x: x+1."),
    ("generator", "A function that yields values lazily using the yield keyword, producing an iterator."),
    ("decorator", "A callable that modifies another function, using @decorator syntax above a function definition."),
    ("context manager", "Manages resources with the with statement; implement __enter__ and __exit__ or use contextlib.") ,
    ("exception handling", "Use try/except/finally blocks to catch and handle exceptions in Python."),
]

JAVA_CONCEPTS = [
    ("class", "A blueprint for objects in Java. Defined with the class keyword and contains fields and methods."),
    ("interface", "A contract that classes can implement; defines method signatures without implementations."),
    ("inheritance", "A mechanism where one class (subclass) extends another (superclass) to reuse code."),
    ("polymorphism", "Ability to treat objects of different classes through a common interface; method overriding."),
    ("encapsulation", "Hiding internal state and requiring all interaction via methods; use private fields and getters/setters."),
    ("abstraction", "Simplifying complex reality by modeling classes appropriate to the problem; interfaces/abstract classes."),
    ("exception handling", "Use try/catch/finally blocks and checked/unchecked exceptions in Java."),
    ("generics", "Enable types (classes and interfaces) to be parameters when defining classes, interfaces, and methods."),
    ("thread", "A unit of execution in Java; use Thread or Runnable and synchronize shared state properly."),
    ("lambda (Java)", "Anonymous functions introduced in Java 8 using the -> syntax; used for functional-style operations.")
]

PY_SYNTAX = [
    ("create a tuple", "t = (1, 2, 3)"),
    ("create a list", "l = [1, 2, 3]\n# append: l.append(4)"),
    ("dict comprehension", "d = {k: v for k, v in [('a',1),('b',2)]}"),
    ("open file", "with open('file.txt') as f:\n    data = f.read()"),
    ("define function", "def add(a, b):\n    return a + b"),
]

JAVA_SYNTAX = [
    ("define a class", "public class Person {\n  private String name;\n  public Person(String n) { this.name = n; }\n}") ,
    ("for loop", "for (int i = 0; i < 10; i++) { System.out.println(i); }"),
    ("try/catch", "try { /* code */ } catch (Exception e) { e.printStackTrace(); }"),
    ("lambda example", "Runnable r = () -> System.out.println(\"hi\");"),
    ("generic list", "List<String> names = new ArrayList<>();"),
]


def generate_rows(add):
    rows = []
    i = 1

    # alternate between concept definitions and syntax examples for Python and Java
    while len(rows) < add:
        for key, desc in PY_CONCEPTS:
            if len(rows) >= add:
                break
            q = f"What is {key} in Python?"
            a = desc
            rows.append((i, q, a))
            i += 1
        for key, code in PY_SYNTAX:
            if len(rows) >= add:
                break
            q = f"Show Python syntax to {key}."
            a = f"Example:\n{code}"
            rows.append((i, q, a))
            i += 1
        for key, desc in JAVA_CONCEPTS:
            if len(rows) >= add:
                break
            q = f"What is {key} in Java?"
            a = desc
            rows.append((i, q, a))
            i += 1
        for key, code in JAVA_SYNTAX:
            if len(rows) >= add:
                break
            q = f"Show Java syntax: {key}."
            a = f"Example:\n{code}"
            rows.append((i, q, a))
            i += 1

    return rows[:add]


def append_to_csv(out_path: Path, rows):
    max_id = 0
    if out_path.exists():
        with open(out_path, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for r in reader:
                try:
                    iid = int(r.get('id', 0))
                    if iid > max_id:
                        max_id = iid
                except Exception:
                    continue

    # adjust ids to continue from max_id
    adjusted = []
    cur = max_id + 1
    for _, q, a in rows:
        adjusted.append((cur, q, a))
        cur += 1

    with open(out_path, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        # write header if file is new
        if max_id == 0 and f.tell() == 0:
            writer.writerow(['id', 'question', 'answer'])
        for r in adjusted:
            writer.writerow(r)

    return len(adjusted)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default='faq_dataset.csv')
    parser.add_argument('--add', type=int, default=500)
    args = parser.parse_args()

    base = Path(__file__).parent
    out = base / args.out
    rows = generate_rows(args.add)
    count = append_to_csv(out, rows)
    print(f'Appended {count} programming/ML concept rows to {out}')


if __name__ == '__main__':
    main()
