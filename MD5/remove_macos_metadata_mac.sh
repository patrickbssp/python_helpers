#!/bin/bash

find $1 \( -name "*.cbz" -o -name "*.zip" \) -print -exec zip -d {} "__MACOSX/*" \;
