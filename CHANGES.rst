CHANGELOG
=========

.. towncrier release notes start

tabliczka 0.13.0 (2027-01-02)
=============================

Features
--------

- The start page shows the largest number each operation will use instead of "jak zwykle", and shows limits only for the ticked operations. (`#25 <https://github.com/fizyk/tabliczka/issues/25>`__)
- The summary has a "Zacznij od nowa" button that goes back to the start page, so there is no need to close the program to practise again. (`#29 <https://github.com/fizyk/tabliczka/issues/29>`__)
- The window now looks like a page of a squared maths notebook, with larger letters in a font made for children learning to read. Mistakes are marked in dark orange instead of red. (`#77 <https://github.com/fizyk/tabliczka/issues/77>`__)


tabliczka 0.12.0 (2026-12-31)
=============================

Features
--------

- On Windows, install the program with ``tabliczka-setup.exe``; it should open sooner. Delete the old ``tabliczka.exe``; your saved settings stay. (`#70 <https://github.com/fizyk/tabliczka/issues/70>`__)


tabliczka 0.11.0 (2026-12-30)
=============================

Features
--------

- Set the limits for each operation separately, next to it on the start page, so that one drill can, for example, add up to 100 and multiply up to 30. For division the largest factor is now named as the largest divisor and quotient. Your saved limits are kept, applied to each chosen operation. (`#66 <https://github.com/fizyk/tabliczka/issues/66>`__)


tabliczka 0.10.0 (2026-12-27)
=============================

Breaking changes
----------------

- The program now has only the window. The text command line, started with
  ``tabliczka --imie ...`` or ``main.py``, is gone; choose the name and the drill on
  the start page instead. ``uv run tabliczka`` still works and opens the window. (`#64 <https://github.com/fizyk/tabliczka/issues/64>`__)


Features
--------

- The question page has an "Odpowiedz" button, so a child no longer needs to press Enter to answer. (`#53 <https://github.com/fizyk/tabliczka/issues/53>`__)


Miscellaneous
-------------

- `#16 <https://github.com/fizyk/tabliczka/issues/16>`__


tabliczka 0.9.0 (2026-12-13)
============================

Features
--------

- The largest number now limits the biggest number in each question: the product in
  multiplication, so 30 no longer asks ``12x25``, the dividend in division, and the
  square or the cube. Without a chosen largest number, these questions go up to 100,
  and cubes up to 125. (`#60 <https://github.com/fizyk/tabliczka/issues/60>`__)
- The largest factor, set next to the largest number in the window or with
  ``--max-czynnik`` on the command line, keeps both factors in multiplication within
  it, and the divisor and the answer in division, so a largest number of 30 with a
  largest factor of 10 no longer asks ``2x15``. (`#62 <https://github.com/fizyk/tabliczka/issues/62>`__)


tabliczka 0.8.0 (2026-12-12)
============================

Features
--------

- Each Windows release now comes with ``NOTICES.txt`` and ``LICENSE.txt`` beside
  ``tabliczka.exe``. ``NOTICES.txt`` names Python and the libraries the program
  contains: Qt for Python and Qt under the GNU Lesser General Public License, version 3,
  with links to their source code, and the copyright and licence notices of the others.
  ``LICENSE.txt`` holds the GNU General Public License, version 3. (`#48 <https://github.com/fizyk/tabliczka/issues/48>`__)


tabliczka 0.7.1 (2026-11-20)
============================

Miscellaneous
-------------

- `#40 <https://github.com/fizyk/tabliczka/issues/40>`__


tabliczka 0.7.0 (2026-11-19)
============================

Features
--------

- Three new operations to practise: division with remainder ("Dzielenie z resztą"),
  squares ("Kwadraty") and cubes ("Sześciany"). In division with remainder the child
  types the quotient and then the remainder, and both must be right. The largest number
  limits the divisor and the quotient, or the number being squared or cubed; by default
  it is 10, and 5 for cubes. On the command line, choose them with ``--dzialanie`` as
  ``dzielenie-z-reszta``, ``kwadraty`` and ``szesciany``; ``cwiczenie`` without
  ``--dzialanie`` now practises all seven operations. (`#7 <https://github.com/fizyk/tabliczka/issues/7>`__)


Miscellaneous
-------------

- `#21 <https://github.com/fizyk/tabliczka/issues/21>`__


tabliczka 0.6.0 (2026-11-14)
============================

Features
--------

- The Windows program tells you when a newer version is out: at start it checks GitHub,
  and when there is one it names the version at the top of the window, with a link to
  its download page. It downloads nothing itself. With no internet connection, or when
  GitHub does not answer, the program works as before and says nothing. (`#39 <https://github.com/fizyk/tabliczka/issues/39>`__)


tabliczka 0.5.0 (2026-11-12)
============================

Features
--------

- The window remembers the name and the drill last started, separately for each Windows
  account, and shows them on the start page ready to change. On the first start no
  operations are chosen, so the child picks the ones they have learnt. The name and the
  drill are kept in ``profile.json`` in the account's ``AppData\Roaming\tabliczka``
  folder. (`#6 <https://github.com/fizyk/tabliczka/issues/6>`__)


Miscellaneous
-------------

- The code now uses the full name for the largest number; the program works as before. (`#32 <https://github.com/fizyk/tabliczka/issues/32>`__)
- The way the code is organised has changed; the program works as before. (`#33 <https://github.com/fizyk/tabliczka/issues/33>`__)


tabliczka 0.4.1 (2026-11-08)
============================

Miscellaneous
-------------

- The window was reorganised behind the scenes, ready for new drills; it works as
  before. (`#23 <https://github.com/fizyk/tabliczka/issues/23>`__)


tabliczka 0.4.0 (2026-11-07)
============================

Features
--------

- The Windows program is now a window instead of a console. It asks for the name and
  the drill (the operations, the largest number and the number of questions), then
  shows one question at a time: Enter checks the answer, the result shows in green or
  red, and the ``Koniec`` button shows the summary. An unexpected error shows in a
  message instead of closing the window. The command line stays for running from
  source. (`#5 <https://github.com/fizyk/tabliczka/issues/5>`__)


Miscellaneous
-------------

- Check the changelog with rstcheck without failing on the section headings each release repeats.


tabliczka 0.3.0 (2026-11-05)
============================

Features
--------

- Add the ``cwiczenie`` command, which drills any combination of addition,
  subtraction, multiplication and division chosen with ``--dzialanie``, all four by
  default. Every drill command takes ``--max``, the largest number (the sum for
  addition, the minuend for subtraction, each factor for multiplication and
  division), and ``--pytania``, the number of questions before the summary. Addition
  now defaults to a sum of at most 20, and subtraction to a minuend of at most 20.
  The summary shows each operation's wrong answers only when that operation has
  any. (`#4 <https://github.com/fizyk/tabliczka/issues/4>`__)


tabliczka 0.2.0 (2026-11-02)
============================

Breaking changes
----------------

- The learner's name is now given with ``--imie``, so ``tabliczka Ala dodawanie`` becomes ``tabliczka --imie Ala dodawanie``. Started without a name or a drill, the program asks for them. (`#3 <https://github.com/fizyk/tabliczka/issues/3>`__)


Features
--------

- Each release attaches a Windows program, ``tabliczka.exe``, that runs without installing Python. Typing ``koniec`` ends a drill, and the program's window stays open after the summary until a key is pressed. (`#2 <https://github.com/fizyk/tabliczka/issues/2>`__)


Miscellaneous
-------------

- Publish versioned releases with a changelog, built with uv_build and released with tbump and towncrier. (`#1 <https://github.com/fizyk/tabliczka/issues/1>`__)
- Check formatting, linting and typing with pre-commit, using ruff and ty. (`#11 <https://github.com/fizyk/tabliczka/issues/11>`__)
