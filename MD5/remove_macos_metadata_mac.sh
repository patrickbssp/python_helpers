#!/bin/bash

find . -name "*.cbz" -o -name "*.zip" -print -exec zip -d {} "__MACOSX/*" "__MACOSX/" \;
