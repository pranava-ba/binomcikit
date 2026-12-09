# `methods` — the extended-method registry

```{eval-rst}
.. module:: binomcikit.methods
```

One `MethodSpec` per extended method is the single source of truth read by `bk.ci`, the plotting layer and the access layer, so a method
added here is available everywhere (including the whole metric engine) with no extra wiring.

```{eval-rst}
.. autofunction:: binomcikit.methods.list_methods
```

```{eval-rst}
.. autofunction:: binomcikit.methods.describe
```

```{eval-rst}
.. autofunction:: binomcikit.methods.lookup
```

```{eval-rst}
.. autoclass:: binomcikit.methods.MethodSpec
   :members: table, row, accepts
```
