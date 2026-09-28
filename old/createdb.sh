#!/bin/bash
createdb flamerboard
psql -d flamerboard < schema.sql
psql -d flamerboard < loremIpsum.sql
