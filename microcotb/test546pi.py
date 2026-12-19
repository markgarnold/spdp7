import microcotb
from microcotb.clock import Clock
from microcotb.triggers import ClockCycles
from microcotb.triggers import Timer
from ttboard.cocotb.dut import DUT

tt.shuttle[546].enable()
dut = DUT()
dut._log.info("enabled project, running, running tests")
max_clock_cycles = 5400000 

def init_m():
    m=[]
    for i in range(0, 128):
        m.append(0)
    m[0o0100] = 0o7200;
    m[0o0101] = 0o7001;
    m[0o0102] = 0o3143;
    m[0o0103] = 0o3150;
    m[0o0104] = 0o1146;
    m[0o0105] = 0o3142;
    m[0o0106] = 0o1147;
    m[0o0107] = 0o3145;
    m[0o0110] = 0o3144;
    m[0o0111] = 0o7300;
    m[0o0112] = 0o1143;
    m[0o0113] = 0o7040;
    m[0o0114] = 0o7020;
    m[0o0115] = 0o7001;
    m[0o0116] = 0o1145;
    m[0o0117] = 0o7430;
    m[0o0120] = 0o5124;
    m[0o0121] = 0o3145;
    m[0o0122] = 0o2144;
    m[0o0123] = 0o5111;
    m[0o0124] = 0o7200;
    m[0o0125] = 0o1142;
    m[0o0126] = 0o7010;
    m[0o0127] = 0o7200;
    m[0o0130] = 0o1144;
    m[0o0131] = 0o7430;
    m[0o0132] = 0o7041;
    m[0o0133] = 0o1150;
    m[0o0134] = 0o3150;
    m[0o0135] = 0o2143;
    m[0o0136] = 0o2143;
    m[0o0137] = 0o2142;
    m[0o0140] = 0o5106;
    m[0o0141] = 0o7402;
    m[0o0142] = 0o0000;
    m[0o0143] = 0o0000;
    m[0o0144] = 0o0000;
    m[0o0145] = 0o0000;
    m[0o0146] = 0o7600;
    m[0o0147] = 0o7640;
    m[0o0150] = 0o0000;
    return m

def read_m(m,ma,ba):
    word = m[ma]
    return 1&(word>>ba)

def write_m(m,ma,ba,mb):
    m[ma] &= 4095-(1 << ba)
    m[ma] |= mb << ba
    return m
 
def display_m(m):
    for i in range(0o0100, 0o0127):
        print(oct(i+0o10000)[3:]+' '+oct(m[i]+0o10000)[3:])

def log_m(m,dut):
    dut._log.info(" ")
    for i in range(0o0100, 0o0151):
        dut._log.info(oct(i+0o10000)[3:]+'/'+oct(m[i]+0o10000)[3:])

def bitdisplay_m(m):
    for i in range(0o0100, 0o0106):
        for j in range(11,-1,-1):
            print(read_m(m,i,j),end='')
        print('')

@microcotb.test()
async def test_project(dut):
    m = init_m()
    #dut._log.info("Start")
    clock = Clock(dut.clk, 1000, units="us")
    microcotb.start_soon(clock.start())
    # Reset
    #dut._log.info("Reset")
    dut.ena.value = 1
    dut.ui_in.value = 0
    #dut.uio_in.value = 0
    dut.uio_oe_pico.value = 0 # all inputs on our side, ie microcotb
    dut.rst_n.value = 0
    await ClockCycles(dut.clk, 10)
    dut.rst_n.value = 1
    dut._log.info("Test PDP8: pi")
    await ClockCycles(dut.clk, 10)
    contin = 1
    dut.ui_in.value = contin << 1
    halt = int(dut.uo_out.value) >> 7
    counter = 0
    while halt == 1:
        await ClockCycles(dut.clk, 1)
        dut.ui_in.value = contin << 1
        halt = int(dut.uo_out.value) >> 7
        dut._log.info("halted "+str(dut.uo_out.value))
    while (halt == 0) and (counter < max_clock_cycles):
        #dut._log.info("  run out "+str(dut.uo_out.value)+" "+str(dut.uio_out.value)+" counter="+str(counter))
        halt = int(dut.uo_out.value) >> 7
        ma = int(dut.uo_out.value) & 0x7f
        write = int(dut.uio_out.value) >>5
        mb = (int(dut.uio_out.value) >> 4) & 1
        ba = int(dut.uio_out.value) & 0xf
        if (halt == 0) and (write == 0):  #active low write during run
            m=write_m(m,int(ma),int(ba),int(mb))
            membus = int(mb)
            #dut._log.info("write "+str(mb)+" ma="+str(ma)+" ba="+str(ba))
        else:
            membus = read_m(m,int(ma),int(ba))
            #dut._log.info("read  "+str(membus)+" ma="+str(ma)+" ba="+str(ba))
            dut.ui_in.value = (contin<<1)|membus
            #dut._log.info("  run in="+str(dut.ui_in.value)) #this value lags one cycle behind
            #dut.ui_in.value = (contin<<1)|membus
            if ba==11:
                dut._log.info('        '+oct(ma+0o10000)[3:]+'/'+oct(m[ma]+0o10000)[3:])
            else:
                await ClockCycles(dut.clk, 1)
                halt = int(dut.uo_out.value) >> 7
        contin = 0
        await ClockCycles(dut.clk, 1)
        counter += 1
    log_m(m,dut)
    print("counter="+str(counter))
    assert m[0o0150] == 0o6104

runner = microcotb.get_runner()
runner.test(dut)

