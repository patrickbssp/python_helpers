#!/bin/bash

for f in $1/*.{zip,cbz}
do
	zip -d "$f" "__MACOSX/*" "__MACOSX/"
done
