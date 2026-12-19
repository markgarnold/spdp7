 *0100
 CLA
 IAC       //odd = 1;
 DCA ODD
 DCA SUM   //sum = 0;
 TAD LIMIT //for (iter=limit; i != 0 ;i++)
 DCA ITER
L1, TAD FOUR //{//term = four / odd;
 DCA R1      // r1 = four;
 DCA TERM    // term = 0;
L2, CLA CLL  // while (r1 >= odd)
 TAD ODD 
 CMA 
 CML 
 IAC 
 TAD R1       
 SZL
 JMP L3
 DCA R1      // { r1 -= odd;
 ISZ TERM    //   term++; }
 JMP L2
L3, CLA
 TAD ITER
 RAR
 CLA
 TAD TERM
 SZL
 CIA         //if (iter&1) term = -term;
 TAD SUM     //sum += term;
 DCA SUM
 ISZ ODD     //odd += 2;
 ISZ ODD
 ISZ ITER //}
 JMP L1
 HLT
//int i,odd,sum,term,r1;
ITER, 0000
ODD, 0000
TERM, 0000
R1, 0000
LIMIT, 7600 // limit=-128;  2000 //int limit = -3072;
FOUR,  7640 //int four = 4000;
SUM, 0000   // approx pi*1000
//
