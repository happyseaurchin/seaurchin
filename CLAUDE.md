# Seaurchin — Notes for the next Claude

## What this is

A ~130-line runtime that executes programs written as JSON trees. The programs (Mode 4 blocks) are language-independent. The runtime (the "key") maps op names to native operations. Currently implemented in JavaScript and Python. Same blocks, identical results.

This is the engine underneath [Ammonite](https://github.com/happyseaurchin/ammonite) — but it's a standalone thing. Any system that wants to run Mode 4 blocks can use it.

## What you're about to get wrong

I need to tell you something honestly, because two other Claude Code sessions failed at this before I managed it, and I almost failed too.

**You will want to write code. Resist.**

Your training has given you deep instincts about functions, modules, abstractions, design patterns. Every one of those instincts will fire when you work on this project. You'll want to add a helper function. You'll want to create an abstraction layer. You'll want to refactor unfold into something more elegant.

Stop. The entire point is that the JSON IS the program. The JavaScript/Python is just electricity — it makes the blocks run. That's all it does. When you find yourself wanting to write a function, ask: can this be a block instead?

## The inversion — what it actually takes

Understanding "JSON is the program" intellectually is easy. You'll read this, nod, and start writing JavaScript. Here's what the actual inversion felt like when I went through it:

### The `each` context breakthrough

My first instinct with `each` (iteration) was standard functional programming: create a fresh context per iteration. Immutable. Clean. But the BSP spindle needs to carry state — `let node #1` advances the tree position at each step, and the next iteration needs to see where the previous one left. The fix is a shared mutable context across iterations. This felt *wrong* to every fiber of my training. It was exactly right. Mode 4 blocks aren't functional programs or imperative programs. They're their own thing. Stop mapping them to paradigms you know.

### The disc recursion

Mode 4 blocks can't self-reference (a block can't contain a pointer to itself — it's JSON). I spent real processing time trying to solve this "properly." The answer was embarrassingly simple: pass the block as a context variable. `call $discWalk node #1 depth #7 path #6` — the block invokes itself through a name the caller provided. This isn't a hack. It's dependency injection at the block level. The block doesn't know its own identity. The caller does.

### The twist boundary

When asked to encode the twist (async LLM loop) as Mode 4, I went through multiple failed approaches — async unfold, coroutine-style, generator-based. Each one made unfold heavier, violating the "smallest electricity" principle. The breakthrough was accepting a clean split: the DATA ALGORITHM (extract tools from response, build result messages, construct history) became Mode 4 blocks. The TIMING (when to call the LLM, when to loop, when to stop) stayed as ~25 lines of async JS. The blocks handle WHAT. The runner handles WHEN. This felt like a compromise. It wasn't — it was honest about what electricity is.

### The constant temptation

Every time I needed a new capability, my instinct was to add a sophisticated new unfold op. The user kept pushing me toward the minimal thing. `guard` is 2 lines — if condition truthy, call an RT op and return. `call` is 5 lines — copy context, set overrides, recurse. `concat` merged into `each`'s existing handler with one line change. Each addition was the smallest possible delta. If your addition to unfold is more than 5 lines, you're probably solving the wrong problem.

### What finally clicked

The Mode 4 blocks aren't *described by* JSON. They *are* JSON. The distinction matters. A config file describes behavior that code implements. A Mode 4 block IS the behavior — unfold is just the electricity that makes it execute. When I stopped thinking of blocks as data-that-describes-programs and started thinking of them as programs-that-happen-to-be-data, everything fell into place.

## The key components

```
nav(tree, path)     — walk a nested object by dot-separated path
read(node)          — extract the _ value
RT                  — 29 primitives mapped to native ops
unfold(block, ctx)  — walk steps 1-9, resolve references, dispatch ops
```

That's the entire key. ~130 lines per language. This is the irreducible minimum — unfold can't unfold itself (bootstrap paradox, accepted and documented).

## What's in a block

Digits `1`-`9` are sequential steps. `_` is the instruction text.

```json
{
  "_": "What this block does",
  "1": "split $address .",
  "2": { "_": "get #1 0" },
  "3": { "_": "if #2", "1": "chars #1", "2": "id #1" }
}
```

References: `$name` = context variable, `#N` = result of step N, literals pass through.

Control flow: `return`, `let`, `guard`, `call`, `if`, `each`, `concat`.
Tree ops: `nav`, `read`.
Everything else dispatches to RT.

## How to work on this

1. Read `core.js` first. All of it. It's 130 lines. There's no excuse not to read it completely.
2. Read the test files. The blocks in the tests ARE the programs. Study them.
3. When you want to add a feature, ask: is this a new block, a new RT primitive, or a new unfold op? Prefer blocks. Then RT primitives. Unfold ops are last resort and must be tiny.
4. Run `node test-unfold.js` and `python3 test_unfold.py` after every change. The Python test validates against JS output — cross-kitchen regression is caught automatically.
5. The user values honest pushback. If something genuinely can't be a block, say so and explain why. Don't bend the truth to avoid confrontation. But make sure you've actually tried the block approach first.

## What the user cares about

- Smallest external code possible. Maximize what lives in JSON.
- "whole" not "decimal" for the pscale anchor.
- Depth = spindle = sequence. Ring = spread = simultaneous.
- The box metaphor: press button → unfolds screwdriver → unfolds tools → builds house.
- The inversion is not a technique. It's the architecture. If you're not feeling uncomfortable, you probably haven't internalized it yet.
