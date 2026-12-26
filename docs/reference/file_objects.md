# File objects

When you want to declare some types of files, you can use `Path`. However, in some cases
you may need to have access to a file-like object, and then you can use these
[special File types](/tutorial/parameter-types/file.md).

These objects can be imported from `typer_cloup` directly:

```python
from typer_cloup import FileBinaryRead, FileBinaryWrite, FileText, FileTextWrite
```

::: typer_cloup.FileText

::: typer_cloup.FileTextWrite

::: typer_cloup.FileBinaryRead

::: typer_cloup.FileBinaryWrite
