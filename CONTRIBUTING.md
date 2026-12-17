# Helping with funground

Thank you for wanting to make funground better. Every page of the website has two ways in.

## Suggest a change

At the foot of each page, **Suggest a change to this page** opens a new issue here with the page's address filled in.
Select some words on the page first and they are quoted too. Say what is wrong and what it should say. You need a
GitHub account, and GitHub's accounts are for people aged 13 and over: a younger learner can ask a teacher or a parent
to send it.

## Edit the page yourself

The pencil at the top right of a page opens the file the page is made from: a guide chapter, a lesson, an example's
`.py` file, or one of the website's own pages. GitHub makes your own copy, you change the text, and **Propose changes**
sends it as a pull request. Nothing changes on the site until the maintainer has read it and merged it.

Pages made by a program have no pencil: the API reference is made from the docstrings in `funground/`, and the
gallery's index from the examples. To change those, change the docstring or the example.

## Please do not

- write names, schools, ages or any other personal details in an issue or a change: everything here is public;
- send changes to the library's behaviour without an issue first: they are decided in the maintainer's records, and
  the [Semantic Contract](docs/reference/Semantic_Contract.md) says what funground must do.

## Licences

A contribution is under the licence of the file it changes:

- **The library** (`funground/`, `ml/`): the GNU Lesser General Public License, version 2.1 only (`LGPL-2.1-only`),
  as in [LICENSE](LICENSE).
- **The examples** (`examples/`) **and the code in the guide, lessons and Quick Reference**: the Mozilla Public
  License 2.0 (`MPL-2.0`), as in [examples/LICENSE](examples/LICENSE).
- **The documentation's text and pictures** (`docs/`, and the website's own pages): Creative Commons Attribution 4.0
  (`CC BY 4.0`), as in [docs/LICENSE](docs/LICENSE).
- The bundled fonts and the dependencies keep their own licences, listed in
  [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md).

There is nothing to sign.

