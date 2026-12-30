# 40 one-line changes

Each row is one random change to one line, followed by a run of the program's own tests. The ranking was not changed after this test.

| program | file and line | was | became | lines printed | shown | failed tests | named in the shown lines | a reason in the shown lines |
|---|---|---|---|---|---|---|---|---|
| git 2.43.0 | builtin/stash.c:1595 | `if (!(patch_mode \|\| only_staged)) {` | `if (!(patch_mode && only_staged)) {` | 21,470 | 11 | 1 | 1 | none on record |
| git 2.43.0 | builtin/branch.c:947 | `if (!argc \|\| !strcmp(argv[0], "HEAD"))` | `if (!argc && !strcmp(argv[0], "HEAD"))` | 21,491 | 9 | 1 | 1 | none on record |
| git 2.43.0 | config.c:3235 | `else if (value_pattern == CONFIG_REGEX_NONE)` | `else if (value_pattern != CONFIG_REGEX_NONE)` | 22,291 | 20 | 131 | 4 | none on record |
| git 2.43.0 | branch.c:468 | `if (!force)` | `if (force)` | 21,718 | 20 | 21 | 6 | none on record |
| git 2.43.0 | diff.c:5252 | `return 0;` | `return 1;` | 21,627 | 20 | 4 | 4 | none on record |
| git 2.43.0 | ref-filter.c:866 | `return 0;` | `return 1;` | 21,658 | 20 | 9 | 7 | none on record |
| git 2.43.0 | builtin/branch.c:917 | `if (!argc \|\| !strcmp(argv[0], "HEAD"))` | `if (argc \|\| !strcmp(argv[0], "HEAD"))` | 21,491 | 9 | 1 | 1 | none on record |
| git 2.43.0 | config.c:1549 | `if (!strcmp(var, "core.checkroundtripencoding")) {` | `if (strcmp(var, "core.checkroundtripencoding")) {` | 21,566 | 20 | 4 | 4 | none on record |
| git 2.43.0 | branch.c:107 | `if (!origin)` | `if (origin)` | 21,510 | 20 | 2 | 2 | none on record |
| git 2.43.0 | config.c:2855 | `return 0; /* never matches */` | `return 1; /* never matches */` | 21,527 | 20 | 3 | 3 | none on record |
| Redis 7.0.15 | src/quicklist.c:968 | `if (!_quicklistNodeAllowInsert(node, fill, sz)) {` | `if (_quicklistNodeAllowInsert(node, fill, sz)) {` | 452 | 20 | 1 | 1 | yes |
| Redis 7.0.15 | src/quicklist.c:1532 | `assert(node->encoding != QUICKLIST_NODE_ENCODING_LZF);` | `assert(node->encoding == QUICKLIST_NODE_ENCODING_LZF);` | 344 | 20 | 1 | 1 | yes |
| Redis 7.0.15 | src/expire.c:577 | `if (when > LLONG_MAX / 1000 \|\| when < LLONG_MIN / 1000) {` | `if (when > LLONG_MAX / 1000 && when < LLONG_MIN / 1000) {` | 735 | 7 | 2 | 2 | yes |
| Redis 7.0.15 | src/t_hash.c:1128 | `if (c->argc > 4 \|\| (c->argc == 4 && strcasecmp(c->argv[3]->ptr,"withvalues"))) {` | `if (c->argc >= 4 \|\| (c->argc == 4 && strcasecmp(c->argv[3]->ptr,"withvalues"))) {` | 53 | 20 | 1 | 1 | yes |
| Redis 7.0.15 | src/t_hash.c:617 | `if (cmdname[1] == 's' \|\| cmdname[1] == 'S') {` | `if (cmdname[1] == 's' && cmdname[1] == 'S') {` | 732 | 4 | 1 | 1 | yes |
| Redis 7.0.15 | src/listpack.c:723 | `if (vencoding != UCHAR_MAX && ll == vll) {` | `if (vencoding != UCHAR_MAX \|\| ll == vll) {` | 775 | 20 | 14 | 10 | yes |
| Redis 7.0.15 | src/t_zset.c:2499 | `} else if (diff_algo == 2) {` | `} else if (diff_algo != 2) {` | 853 | 20 | 1 | 1 | yes |
| Redis 7.0.15 | src/t_list.c:527 | `long rangeend = (where == LIST_HEAD) ? rangelen - 1 : -1;` | `long rangeend = (where == LIST_HEAD) ? rangelen - 2 : -1;` | 732 | 4 | 1 | 1 | yes |
| Redis 7.0.15 | src/t_hash.c:331 | `if (hi->encoding == OBJ_ENCODING_HT)` | `if (hi->encoding != OBJ_ENCODING_HT)` | 409 | 20 | 1 | 1 | yes |
| Redis 7.0.15 | src/t_zset.c:1012 | `serverAssert(sptr != NULL);` | `serverAssert(sptr == NULL);` | 717 | 20 | 1 | 1 | yes |
| Django 6.1.4 | django/template/loader_tags.py:187 | `template_name = template or ()` | `template_name = template and ()` | 32,477 | 20 | 383 | 6 | yes |
| Django 6.1.4 | django/template/context.py:294 | `if context is not None and not isinstance(context, dict):` | `if context is not None or not isinstance(context, dict):` | 17,502 | 20 | 376 | 3 | yes |
| Django 6.1.4 | django/template/engine.py:25 | `debug=False,` | `debug=True,` | 4,784 | 20 | 2 | 2 | yes |
| Django 6.1.4 | django/utils/regex_helper.py:80 | `while True:` | `while False:` | 5,821 | 20 | 33 | 9 | yes |
| Django 6.1.4 | django/forms/widgets.py:338 | `return self.input_type == "hidden" if hasattr(self, "input_type") else False` | `return self.input_type == "hidden" if hasattr(self, "input_type") else True` | 5,132 | 20 | 13 | 5 | yes |
| Django 6.1.4 | django/utils/ipv6.py:59 | `return True` | `return False` | 4,776 | 11 | 1 | 1 | yes |
| Django 6.1.4 | django/forms/formsets.py:318 | `if i >= self.initial_form_count() and not form.has_changed():` | `if i > self.initial_form_count() and not form.has_changed():` | 4,798 | 19 | 4 | 4 | yes |
| Django 6.1.4 | django/forms/utils.py:194 | `return list(self) == other` | `return list(self) != other` | 5,816 | 20 | 68 | 1 | yes |
| Django 6.1.4 | django/utils/xmlutils.py:36 | `if isinstance(value, str) and _xml_control_chars_re.search(value):` | `if isinstance(value, str) or _xml_control_chars_re.search(value):` | 4,811 | 20 | 4 | 4 | yes |
| Django 6.1.4 | django/utils/deconstruct.py:34 | `if not hasattr(module, name):` | `if hasattr(module, name):` | 4,833 | 20 | 6 | 6 | yes |
| Go 1.27.5 | encoding/json/v2_encode.go:215 | `if err != nil {` | `if err == nil {` | 2,735 | 20 | 9 | 7 | yes |
| Go 1.27.5 | sort/zsortinterface.go:248 | `if other >= length {` | `if other > length {` | 2,599 | 20 | 1 | 1 | yes |
| Go 1.27.5 | text/template/option.go:51 | `if opt == "" {` | `if opt != "" {` | 2,572 | 17 | 1 | 1 | yes |
| Go 1.27.5 | strings/reader.go:78 | `if r.i <= 0 {` | `if r.i < 0 {` | 2,489 | 20 | 2 | 2 | yes |
| Go 1.27.5 | text/template/template.go:97 | `if k == t.name {` | `if k != t.name {` | 2,647 | 5 | 1 | 1 | yes |
| Go 1.27.5 | encoding/json/v2_stream.go:225 | `if err != nil {` | `if err == nil {` | 2,539 | 20 | 19 | 3 | yes |
| Go 1.27.5 | net/url/url.go:422 | `if err != nil {` | `if err == nil {` | 2,527 | 20 | 3 | 3 | yes |
| Go 1.27.5 | sort/sort.go:126 | `func (x IntSlice) Less(i, j int) bool { return x[i] < x[j] }` | `func (x IntSlice) Less(i, j int) bool { return x[i] <= x[j] }` | 2,655 | 6 | 1 | 1 | yes |
| Go 1.27.5 | strings/iter.go:106 | `if start >= 0 {` | `if start > 0 {` | 2,654 | 6 | 1 | 1 | yes |
| Go 1.27.5 | text/template/exec.go:904 | `if typ == reflectValueType && value.Type() != typ {` | `if typ == reflectValueType \|\| value.Type() != typ {` | 2,718 | 20 | 1 | 1 | yes |

git's tests print a diff and the commands of the failed test, so no single line can be called the reason. For the other three programs the reason is a line printed by the test tool, for example `AssertionError: ...` or `reader_test.go:52: ...`.

14 more changes to Django made no test fail, and the report said each time that nothing was new. One more change stopped Django's test program before the first test. The last line shown in that report was the error that stopped it.
