#!/bin/bash
tail -n ${1:-1} "$APPDATA"/Godot/app_userdata/Dear*/play.log | awk -v s=${2:-1} 'NR%s==0'
