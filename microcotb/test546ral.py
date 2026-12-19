import microcotb
from microcotb.clock import Clock
from microcotb.triggers import ClockCycles
from microcotb.triggers import Timer
from ttboard.cocotb.dut import DUT

tt.shuttle[546].enable()
dut = DUT()
dut._log.info("enabled project, running, running tests")
max_clock_cycles = 2100

def init_m():
    m=[]
    for i in range(0, 128):
        m.append(0)
    m[0o0100] = 0o7300; # L, CLA CLL
    m[0o0101] = 0o1116; # TAD LOW 
    m[0o0102] = 0o7004; # RAL 
    m[0o0103] = 0o3116; # DCA LOW
    m[0o0104] = 0o1117; # TAD HI 
    m[0o0105] = 0o7004; # RAL 
    m[0o0106] = 0o3117; # DCA HI 
    m[0o0107] = 0o7004; # RAL 
    m[0o0110] = 0o1116; # TAD LOW
    m[0o0111] = 0o3116; # DCA LOW
    m[0o0112] = 0o2115; # ISZ COUNT
    m[0o0113] = 0o5100; # JMP L
    m[0o0114] = 0o7402; # HLT
    m[0o0115] = 0o7772; # COUNT, -6 
    m[0o0116] = 0o1234; # LOW, 0
    m[0o0117] = 0o5670; # HI,  0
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
    for i in range(0o0100, 0o0127):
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
    dut._log.info("Test PDP8: RAL, ISZ and JMP")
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
    assert m[0o0116] == 0o3456
    assert m[0o0117] == 0o7012

runner = microcotb.get_runner()
runner.test(dut)
