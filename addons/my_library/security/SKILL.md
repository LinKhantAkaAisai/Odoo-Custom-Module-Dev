# Library Security

## Purpose

This folder contains access-control declarations for the library addon.

`ir.model.access.csv` grants members of `base.group_user` read, write, create, and unlink access to `library.book`. There are no additional library-specific groups or record rules in this folder.

When adding models or changing allowed operations, update access rights deliberately and verify them with the intended user groups. Do not rely on menu visibility to protect records.
