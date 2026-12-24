//+------------------------------------------------------------------+
//| PSDL_Execution_EA.mq4                                            |
//| Precision Supply/Demand & Liquidity — conservative MT4 prototype |
//| Attach to M1 chart. Demo-test and validate broker specifications. |
//+------------------------------------------------------------------+
#property strict
#property version "0.10"

input double RiskPercent=0.50;
input double MinimumRR=3.0;
input int MaxSpreadPoints=35;
input int SlippagePoints=20;
input int MagicNumber=6122301;
input int SwingLeft=3;
input int SwingRight=3;
input int ScanBars=180;
input int StopBufferPoints=5;
input int MaxTradesPerDay=3;
input double MaxDailyLossPercent=2.0;
input bool TradeLondonOnly=true;
input int ServerToLondonHours=0; // London hour = server hour + this value
input int LondonStartHour=7;
input int LondonEndHour=16;
input bool AllowBuy=true;
input bool AllowSell=true;
input bool OnePositionPerSymbol=true;
input int SetupMaxAgeM15Bars=12;
input double DisplacementATR=1.2;

datetime lastM1Bar=0;
int tradesToday=0;
int trackedDay=-1;
double dayStartEquity=0;

double Pnt(){ return MarketInfo(Symbol(),MODE_POINT); }
int Dig(){ return (int)MarketInfo(Symbol(),MODE_DIGITS); }

bool NewBar(){
   datetime t=iTime(Symbol(),PERIOD_M1,0);
   if(t!=lastM1Bar){ lastM1Bar=t; return true; }
   return false;
}
bool SessionOK(){
   if(!TradeLondonOnly) return true;
   int h=TimeHour(TimeCurrent())+ServerToLondonHours;
   while(h<0) h+=24; while(h>=24) h-=24;
   return (h>=LondonStartHour && h<LondonEndHour);
}
void UpdateDay(){
   int d=TimeDayOfYear(TimeCurrent());
   if(d!=trackedDay){ trackedDay=d; tradesToday=0; dayStartEquity=AccountEquity(); }
}
bool DailyRiskOK(){
   if(dayStartEquity<=0) return true;
   double dd=100.0*(dayStartEquity-AccountEquity())/dayStartEquity;
   return dd<MaxDailyLossPercent && tradesToday<MaxTradesPerDay;
}
bool HasPosition(){
   for(int i=OrdersTotal()-1;i>=0;i--)
      if(OrderSelect(i,SELECT_BY_POS,MODE_TRADES) && OrderSymbol()==Symbol() &&
         OrderMagicNumber()==MagicNumber) return true;
   return false;
}
bool SwingHigh(int tf,int shift){
   double v=iHigh(Symbol(),tf,shift);
   if(v<=0) return false;
   for(int k=1;k<=SwingLeft;k++) if(iHigh(Symbol(),tf,shift+k)>=v) return false;
   for(int k=1;k<=SwingRight;k++) if(iHigh(Symbol(),tf,shift-k)>v) return false;
   return true;
}
bool SwingLow(int tf,int shift){
   double v=iLow(Symbol(),tf,shift);
   if(v<=0) return false;
   for(int k=1;k<=SwingLeft;k++) if(iLow(Symbol(),tf,shift+k)<=v) return false;
   for(int k=1;k<=SwingRight;k++) if(iLow(Symbol(),tf,shift-k)<v) return false;
   return true;
}
double LastSwing(int tf,bool high,int fromShift){
   for(int s=fromShift;s<ScanBars;s++)
      if(high ? SwingHigh(tf,s) : SwingLow(tf,s))
         return high ? iHigh(Symbol(),tf,s) : iLow(Symbol(),tf,s);
   return 0;
}
// Returns +1/-1 from most recent closed H4 body BOS; 0 when unconfirmed.
int HTFBias(int tf){
   for(int s=SwingRight+2;s<ScanBars;s++){
      double ph=LastSwing(tf,true,s+1), pl=LastSwing(tf,false,s+1);
      if(ph>0 && iClose(Symbol(),tf,s)>ph && iOpen(Symbol(),tf,s)<=ph) return 1;
      if(pl>0 && iClose(Symbol(),tf,s)<pl && iOpen(Symbol(),tf,s)>=pl) return -1;
   }
   return 0;
}
// Finds last opposing candle before an impulsive candle that breaks structure.
// zoneLow/zoneHigh are price bounds; direction +1 demand, -1 supply.
bool FindHTFZone(int tf,int direction,double &zoneLow,double &zoneHigh){
   for(int s=2;s<ScanBars-6;s++){
      double range=iHigh(Symbol(),tf,s)-iLow(Symbol(),tf,s);
      double atr=iATR(Symbol(),tf,14,s);
      if(atr<=0 || range<DisplacementATR*atr) continue;
      double ph=LastSwing(tf,true,s+1), pl=LastSwing(tf,false,s+1);
      bool broke=(direction==1 && iClose(Symbol(),tf,s)>ph && ph>0) ||
                 (direction==-1 && iClose(Symbol(),tf,s)<pl && pl>0);
      if(!broke) continue;
      for(int j=s+1;j<=s+5;j++){
         if(direction==1 && iClose(Symbol(),tf,j)<iOpen(Symbol(),tf,j)){
            zoneLow=iLow(Symbol(),tf,j); zoneHigh=iOpen(Symbol(),tf,j); return true;
         }
         if(direction==-1 && iClose(Symbol(),tf,j)>iOpen(Symbol(),tf,j)){
            zoneLow=iOpen(Symbol(),tf,j); zoneHigh=iHigh(Symbol(),tf,j); return true;
         }
      }
   }
   return false;
}
// M15 setup: recent closed candle sweeps confirmed swing and closes back;
// then a subsequent closed candle body-breaks the opposing internal swing.
bool M15Setup(int direction,double &poiLow,double &poiHigh,double &sweepExtreme){
   for(int s=1;s<=SetupMaxAgeM15Bars;s++){
      double sh=LastSwing(PERIOD_M15,true,s+SwingRight+1);
      double sl=LastSwing(PERIOD_M15,false,s+SwingRight+1);
      bool sweep=(direction==1 && sl>0 && iLow(Symbol(),PERIOD_M15,s)<sl &&
                  iClose(Symbol(),PERIOD_M15,s)>sl) ||
                 (direction==-1 && sh>0 && iHigh(Symbol(),PERIOD_M15,s)>sh &&
                  iClose(Symbol(),PERIOD_M15,s)<sh);
      if(!sweep) continue;
      for(int k=s-1;k>=1;k--){
         double internal= direction==1 ? LastSwing(PERIOD_M15,true,k+SwingRight+1)
                                       : LastSwing(PERIOD_M15,false,k+SwingRight+1);
         bool choch=(direction==1 && internal>0 && iClose(Symbol(),PERIOD_M15,k)>internal) ||
                    (direction==-1 && internal>0 && iClose(Symbol(),PERIOD_M15,k)<internal);
         if(!choch) continue;
         for(int j=k+1;j<=k+5;j++){
            if(direction==1 && iClose(Symbol(),PERIOD_M15,j)<iOpen(Symbol(),PERIOD_M15,j)){
               poiLow=iLow(Symbol(),PERIOD_M15,j); poiHigh=iOpen(Symbol(),PERIOD_M15,j);
               sweepExtreme=iLow(Symbol(),PERIOD_M15,s); return true;
            }
            if(direction==-1 && iClose(Symbol(),PERIOD_M15,j)>iOpen(Symbol(),PERIOD_M15,j)){
               poiLow=iOpen(Symbol(),PERIOD_M15,j); poiHigh=iHigh(Symbol(),PERIOD_M15,j);
               sweepExtreme=iHigh(Symbol(),PERIOD_M15,s); return true;
            }
         }
      }
   }
   return false;
}
double LotsForRisk(double entry,double sl){
   double riskMoney=AccountEquity()*RiskPercent/100.0;
   double tickValue=MarketInfo(Symbol(),MODE_TICKVALUE);
   double tickSize=MarketInfo(Symbol(),MODE_TICKSIZE);
   if(tickValue<=0 || tickSize<=0) return 0;
   double lossPerLot=MathAbs(entry-sl)/tickSize*tickValue;
   if(lossPerLot<=0) return 0;
   double lots=riskMoney/lossPerLot;
   double minLot=MarketInfo(Symbol(),MODE_MINLOT), maxLot=MarketInfo(Symbol(),MODE_MAXLOT);
   double step=MarketInfo(Symbol(),MODE_LOTSTEP);
   lots=MathFloor(lots/step)*step;
   if(lots<minLot) return 0; // never round up beyond risk budget
   return MathMin(lots,maxLot);
}
bool PlaceTrade(int direction,double sl){
   RefreshRates();
   double entry=(direction==1?Ask:Bid);
   double risk=MathAbs(entry-sl);
   if(risk<MarketInfo(Symbol(),MODE_STOPLEVEL)*Pnt()) return false;
   double tp=entry+direction*MinimumRR*risk;
   double lots=LotsForRisk(entry,sl);
   if(lots<=0) return false;
   int type=(direction==1?OP_BUY:OP_SELL);
   int ticket=OrderSend(Symbol(),type,lots,entry,SlippagePoints,
      NormalizeDouble(sl,Dig()),NormalizeDouble(tp,Dig()),
      "PSDL v0.10",MagicNumber,0,(direction==1?clrDodgerBlue:clrTomato));
   if(ticket>0){ tradesToday++; return true; }
   Print("PSDL OrderSend failed: ",GetLastError());
   return false;
}
int OnInit(){
   lastM1Bar=iTime(Symbol(),PERIOD_M1,0);
   UpdateDay();
   Print("PSDL EA initialized on ",Symbol(),". Attach to M1; demo test only.");
   return(INIT_SUCCEEDED);
}
void OnTick(){
   UpdateDay();
   if(!NewBar()) return;
   if(!DailyRiskOK() || !SessionOK()) return;
   if((Ask-Bid)/Pnt()>MaxSpreadPoints) return;
   if(OnePositionPerSymbol && HasPosition()) return;

   int bias=HTFBias(PERIOD_H4);
   if(bias==0) return;
   double h4lo=0,h4hi=0;
   if(!FindHTFZone(PERIOD_H4,bias,h4lo,h4hi)) return;
   double pLo=0,pHi=0,sweep=0;
   if(!M15Setup(bias,pLo,pHi,sweep)) return;

   // Current closed M1 candle must revisit the M15 POI and flip local structure.
   double c=iClose(Symbol(),PERIOD_M1,1), hi=iHigh(Symbol(),PERIOD_M1,1), lo=iLow(Symbol(),PERIOD_M1,1);
   if(hi<MathMin(pLo,pHi) || lo>MathMax(pLo,pHi)) return;
   double localHigh=LastSwing(PERIOD_M1,true,SwingRight+2);
   double localLow=LastSwing(PERIOD_M1,false,SwingRight+2);
   bool flip=(bias==1 && localHigh>0 && c>localHigh) ||
             (bias==-1 && localLow>0 && c<localLow);
   if(!flip) return;

   // HTF zone alignment: M15 POI must overlap H4 POI.
   if(MathMax(MathMin(pLo,pHi),MathMin(h4lo,h4hi)) >
      MathMin(MathMax(pLo,pHi),MathMax(h4lo,h4hi))) return;
   double sl=(bias==1 ? MathMin(sweep,lo)-StopBufferPoints*Pnt()
                      : MathMax(sweep,hi)+StopBufferPoints*Pnt());
   PlaceTrade(bias,sl);
}
