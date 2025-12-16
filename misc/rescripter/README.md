# rescipter
For this challenge, we are asked to connect to a remote server.

Connecting will print out a bunch of python functions, as seen in `example-output.txt`.

Looking at the code, there are a bunch of functions `funtime_X(p, w)` and a target function `get_flag()`.

The `main` function at the end calls a `funtime_X` function. For example, `funtime45(input, 0)`.

Each `funtime_X` function does a switch-case on the first letter of `p`. Then it calls other funtime functions adding different values to w.

A single funtime function (`funtime_12` in the example) calls the `get_flag` function and expects a specific value of `w`.

So we can sort of map this as a maze/graph problem. Each node is represented by (function_number, w), and each edge is represented by the outgoing function calls.

The solve script can be found in `solve.py`.

Flag: `blahaj{D0_Y0U_l1K3_9R4Ph_7h30RY?_1_l1k3_9R4ph_7H30ry!}`