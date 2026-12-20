# NOTATION.md Format

## Structure

```md
# Notation

The conventions of the math in {Project}'s glossary, ADRs, issues and docstrings. Symbols are the usual ones of {the discipline}, and any other is defined where it is used.

## Indices

- $i$ and $j$ run over the $d$ directions, and a repeated index is summed.
- $\partial_j = \partial / \partial x_j$.

## Averages

- $\langle \cdot \rangle$ is the mean over the domain.
```

## Rules

- **Conventions, not a nomenclature.** Record how the math is written (summation, signs, normalizations, index orders, averages, typography), never what each symbol stands for. A symbol that is not the discipline's usual one is defined where it is used, in the docstring, the glossary entry or the ADR.
- **Keep a convention only if a formula depends on it.** Add one when a definition, a docstring or a spec needs it to be unambiguous.
- **Write the normalization out.** A convention that fixes a factor, such as a Fourier transform or a wavenumber, states it as a formula.
- **Group conventions under subheadings** when natural clusters emerge.
- **One root `NOTATION.md`**, even when a `GLOSSARY-MAP.md` splits the glossary into contexts: two contexts writing the same math two ways is a clash to resolve.
- Create it lazily, when the first convention is fixed. A project without math has none.
