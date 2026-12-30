#!/bin/sh
# Run the full test suite of git 2.43.0 with tourniquet, twice unchanged and once with one "!" removed.
#   sh run.sh FOLDER      the unpacked source of git 2.43.0. Each run takes 5 to 10 minutes on 4 cores.
set -eu
cd "$1"
printf '%s\n' NO_CURL=1 NO_OPENSSL=1 NO_EXPAT=1 NO_GETTEXT=1 NO_PERL=1 NO_PYTHON=1 NO_TCLTK=1 CFLAGS=-O1 > config.mak
export GIT_TEST_OPTS=-v MAKEFLAGS="-k -j4"
make > /dev/null
tourniquet make test
tourniquet make test
cp builtin/branch.c /tmp/branch.c
sed -i 's/if (!quiet)/if (quiet)/' builtin/branch.c
make > /dev/null
tourniquet make test || true
cp /tmp/branch.c builtin/branch.c
make > /dev/null
