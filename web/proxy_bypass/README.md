# proxy-bypass
There are 2 checks done in the firewall:
1. http-request deny if { path_beg /getflag }
2. http-request deny if { cook(user) -m found }

Refer to writeup https://balsn.tw/ctf_writeup/20200404-midnightsunctf2020quals/. I found this by searching "ha proxy vs flask"

For the first one, request `//getflag` instead. It resolves to `/getflag`, but doesn't start exactly with `/getflag`
For the cookie, inject a byte after user cookie.
So it will be `user\x0b=admin`. Do this using burpsuite hex mode.