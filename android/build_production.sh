#!/bin/bash

eas build --profile production --platform android --local
adb install *.apk
