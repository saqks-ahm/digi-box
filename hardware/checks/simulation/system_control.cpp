// Stock uBITX v5 firmware fragments: afarhan/ubitx_v5, GNU GPL v3.
// Original source states GPL v3; https://www.gnu.org/licenses/gpl-3.0.html
// Host test harness added for Digi Box simulation. Not AVR firmware emulation.
#include <iostream>
#include <cassert>
using byte=unsigned char;
constexpr int TX_RX=7, PTT=17, TX_SSB=0, TX_CW=1, VFO_A=16, VFO_B=20;
int inTx=0, txCAT=0, cwTimeout=0, ritOn=0, splitOn=0,vfoActive=VFO_A;
int isUSB=1,isUsbVfoA=1,isUsbVfoB=1,pinPTT=1,txOutput=0,elapsed=0;
unsigned long frequency=7100000,ritRxFrequency=0,ritTxFrequency=7100000;
unsigned long vfoA=7100000,vfoB=14074000,usbCarrier=11052000,sideTone=800;
void digitalWrite(int,int value){txOutput=value;}
int digitalRead(int){return pinPTT;}
void setFrequency(unsigned long f){frequency=f;}
void updateDisplay(){}
void si5351bx_setfreq(int,unsigned long){}
void active_delay(int ms){elapsed+=ms;}
struct SerialMock {void write(byte*,int){}} Serial;

void startTx(byte txMode){
  unsigned long tx_freq = 0;  
    
  digitalWrite(TX_RX, 1);
  inTx = 1;
  
  if (ritOn){
    //save the current as the rx frequency
    ritRxFrequency = frequency;
    setFrequency(ritTxFrequency);
  }
  else 
  {
    if (splitOn == 1) {
      if (vfoActive == VFO_B) {
        vfoActive = VFO_A;
        isUSB = isUsbVfoA;
        frequency = vfoA;
      }
      else if (vfoActive == VFO_A){
        vfoActive = VFO_B;
        frequency = vfoB;
        isUSB = isUsbVfoB;        
      }
    }
    setFrequency(frequency);
  }

  if (txMode == TX_CW){
    //turn off the second local oscillator and the bfo
    si5351bx_setfreq(0, 0);
    si5351bx_setfreq(1, 0);

    //shif the first oscillator to the tx frequency directly
    //the key up and key down will toggle the carrier unbalancing
    //the exact cw frequency is the tuned frequency + sidetone
    if (isUSB)
      si5351bx_setfreq(2, frequency + sideTone);
    else
      si5351bx_setfreq(2, frequency - sideTone); 
  }
  updateDisplay();
}

void stopTx(){
  inTx = 0;

  digitalWrite(TX_RX, 0);           //turn off the tx
  si5351bx_setfreq(0, usbCarrier);  //set back the cardrier oscillator anyway, cw tx switches it off

  if (ritOn)
    setFrequency(ritRxFrequency);
  else{
    if (splitOn == 1) {
      //vfo Change
      if (vfoActive == VFO_B){
        vfoActive = VFO_A;
        frequency = vfoA;
        isUSB = isUsbVfoA;        
      }
      else if (vfoActive == VFO_A){
        vfoActive = VFO_B;
        frequency = vfoB;
        isUSB = isUsbVfoB;        
      }
    }
    setFrequency(frequency);
  }
  updateDisplay();
}

void checkPTT(){	
  //we don't check for ptt when transmitting cw
  if (cwTimeout > 0)
    return;
    
  if (digitalRead(PTT) == 0 && inTx == 0){
    startTx(TX_SSB);
    active_delay(50); //debounce the PTT
  }
	
  if (digitalRead(PTT) == 1 && inTx == 1)
    stopTx();
}

void catCommand(int command){byte response[1]={0};switch(command){
  case 0x08: // PTT On
    if (!inTx) {
      response[0] = 0;
      txCAT = true;
      startTx(TX_SSB);
      updateDisplay();
    } else {
      response[0] = 0xf0;
    } 
    Serial.write(response,1);
    updateDisplay();
    break;

  case 0x88 : //PTT OFF
    if (inTx) {
      stopTx();
      txCAT = false;
    }
    response[0] = 0;
    Serial.write(response,1);
    updateDisplay();
    break;


}}

int main(){
 int passed=0;
 pinPTT=1;checkPTT();assert(!inTx && !txOutput);passed++;
 pinPTT=0;checkPTT();assert(inTx && txOutput && elapsed==50);passed++;
 pinPTT=1;checkPTT();assert(!inTx && !txOutput);passed++;
 catCommand(0x08);assert(inTx && txCAT && txOutput);passed++;
 // Same loop guard as stock loop(): CAT TX inhibits checkPTT.
 if(!txCAT){checkPTT();}
 assert(inTx && txCAT);passed++;
 // Disconnecting the CAT path sends no OFF command; TX remains latched.
 bool cat_connected=false;if(cat_connected)catCommand(0x88);
 if(!txCAT){checkPTT();}
 assert(inTx && txCAT);passed++;
 cat_connected=true;if(cat_connected)catCommand(0x88);
 assert(!inTx && !txCAT && !txOutput);passed++;
 cwTimeout=100;pinPTT=0;checkPTT();assert(!inTx);passed++;
 std::cout << "{\"stock_control_fragment_tests\":" << passed
 << ",\"failed\":0,\"full_AVR_emulation\":false,\"USB_packets_executed\":false}\n";
}
