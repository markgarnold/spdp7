# Testing the Fabricated Chip

I received the Tiny Tapeout Demoboard with my Serial PDP8 (mux address 546) in July 2026, 
but set it aside for a few months because I was a bit overwhelmed by the complexity of 
the system surrounding my design.  I needed to emulate the serial memory (as was done in cocotb for 
post-synthesis testing), but I didn't realize the on-board micropython would enable me to do such things.

When I got back to trying to test my design, I asked AI (Gemini 3.5) for help, and it explained this and
also suggested using USB connected to Chrome (which supports web serial API) with the Tiny Tapeout Commander, 
which is a very nice tool.  It took a few weeks for me to adjust the original test in cocotb to microcotb 
(all of the documentation is on the Tiny Tapeout site, but it is a bit confusing).  

### Files in this folder
This folder has several tests I created:  ``test546ww.py`` (a quick test of TAD and DCA, part of the original cocotb tests);
``test546wwa.py`` (a quick test of AND, part of the original cocotb tests);
``test546wwi.py`` (a loop test of ISZ and JMP, part of the original cocotb tests);
``test546wwm.py`` (a quick test of microinstructions);
``test546ral.py`` (24-bit rotation); and
``test546pi.py`` (calculate 12-bit approximation of pi with Taylor series for atan(1)).
With Tiny Tapeout Commander, all that is required is to click the REPL tab, and paste in the Python code for the
desired test.  The "ww" in the file names is because I had to add an extra write cycle to microcotb that was not needed in cocotb.
The fabricated serial PDP8 passed all these tests.

The pi program is much more extensive than the others.  Given that I said 50 Hz in ``info.yaml`` (instead of the 50 MHz I meant to specify), 
test546pi.py takes about a day to complete.  It does everything with fixed point arithmetic (scaled by 1000 decimal).  The idea is
``1000*pi = 4000*atan(1) = 4000/1 - 4000/3 + 4000/5 - 4000/7 + 4000/9 ... = 3140`` which in octal is ``6104``.  It takes nested loops to accomplish this: an 
outer loop for summing the reciprocals of odd denominators, and an inner loop for each quotient. I use the very inefficient "Childish" 
division algorithm from p.318 of my book (Peano division).  This inefficient approach is useful for testing since it means millions of clock cycles 
must yield correct bits to obtain decimal 3.14 as the final result.  For more details, see the comments in ``pdppi.asm`` and ``pdppi.prn``. 

### Acknowledgements

The designers of PDP8 (including Ed de Castro and Gordon Bell) made a useful machine out of minimal 1960s hardware, which makes a project like this
easier. The late David Winkel introduced me to this in the 1970s with the book, *The Art of Digital Design*, (coauthored with Frank Prosser)
and with their TTL emulation of the PDP8, the LD12.  
Two decades later, this inspired me to use subsets of the PDP8 as examples in my book, *Verilog Digital Computer Design*.  
Several of my students at that time, including Freddy Engineer, Neal Sample, Susan Taylor McClendon, Philip Schlump and Tony Wallace contributed to this, 
as did my late wife Karolyn.  Dave's son, Mark, also helped.
James Shuler helped develop our VITO tool used to create the design fabricated here.

And I have a big thank you to the Tiny Tapeout team for making an old nerd's dream of making a PDP8 on a chip possible.
