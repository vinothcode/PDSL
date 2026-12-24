//+------------------------------------------------------------------+
//| TradingBible_Execution_EA.mq4                                     |
//| Fully automatic price-action interpretation of the supplied book|
//| No harmonic patterns and no indicator-based signals.             |
//+------------------------------------------------------------------+
#property strict

input int    MagicNumber=241224;
input double Lots=0.01;                 // software default; book gives no sizing rule
input int    SlippagePoints=30;
input int    PivotDepth=2;               // software interpretation, not a book parameter
input int    ScanBars=180;
input int    StopBufferPoints=30;        // software interpretation
input int    MaxSpreadPoints=0;          // 0 = no extra spread gate
input bool   ManualNewsPause=false;      // MT4 has no built-in reliable news calendar
input bool   EnableLong=true;
input bool   EnableShort=true;
input bool   DrawObjects=true;
input bool   EnableEURUSDManagement=true;
input int    PartialClosePercent=20;
input int    ManagementSlippage=30;
input bool   EnableDiagnostics=true;     // logs rule pass/fail counts; does not alter entries
input bool   DetailedM1Diagnostics=true; // logs exact M1 retest/overlap evidence; no trade-rule changes

datetime g_lastM1=0;
datetime g_lastSignal=0;
datetime g_lastM15Bar=0;
string   PREFIX="TB_";
bool g_m15SweepPending[2],g_m15SetupReady[2],g_m15SetupConsumed[2];
bool g_m1BreakPending[2];
datetime g_m1BreakTime[2];
datetime g_m15SweepTime[2],g_m15ReadyTime[2];
double g_m15ChochLevel[2],g_m15ZoneLow[2],g_m15ZoneHigh[2];
datetime g_m15ZoneTime[2];
int g_diag[28];
string g_diagNames[28]={
 "H4 trend pass","H4 trend fail","H4 premium/discount pass","H4 premium/discount fail",
 "H4 POI found","H4 POI missing","H4 POI touch pass","H4 POI touch fail",
 "M15 pivots pass","M15 pivots fail","M15 liquidity sweep pass","M15 liquidity sweep fail",
 "M15 CHoCH pass","M15 CHoCH fail","M15 POI found","M15 POI missing",
 "M1 confirmation pass","M1 pivot data fail",
 "H4 pivot data pass","H4 pivot data fail","M1 structure break pass","M1 structure break fail",
 "M1 zone retest pass","M1 zone retest fail","M1 candle-zone overlap pass","M1 candle-zone overlap fail",
 "Target/stop geometry pass","Target/stop geometry fail"
};
void Diag(int id){if(EnableDiagnostics && id>=0 && id<28) g_diag[id]++;}
void PrintDiagSummary()
{
   if(!EnableDiagnostics) return;
   Print("===== TradingBible diagnostic summary: ",Symbol()," =====");
   for(int i=0;i<28;i++) Print(g_diagNames[i]," = ",g_diag[i]);
   Print("===== End TradingBible diagnostic summary =====");
}


bool NewM1Bar()
{
   datetime t=iTime(Symbol(),PERIOD_M1,0);
   if(t<=0 || t==g_lastM1) return(false);
   g_lastM1=t; return(true);
}
double PipSize()
{
   if(Digits==3 || Digits==5) return(Point*10.0);
   return(Point);
}
bool HasPosition()
{
   for(int i=OrdersTotal()-1;i>=0;i--)
      if(OrderSelect(i,SELECT_BY_POS,MODE_TRADES))
         if(OrderSymbol()==Symbol() && OrderMagicNumber()==MagicNumber &&
            (OrderType()==OP_BUY || OrderType()==OP_SELL)) return(true);
   return(false);
}
bool PivotHigh(int tf,int sh,int depth)
{
   double v=iHigh(Symbol(),tf,sh);
   if(v<=0) return(false);
   for(int k=1;k<=depth;k++)
      if(iHigh(Symbol(),tf,sh-k)>=v || iHigh(Symbol(),tf,sh+k)>v) return(false);
   return(true);
}
bool PivotLow(int tf,int sh,int depth)
{
   double v=iLow(Symbol(),tf,sh);
   if(v<=0) return(false);
   for(int k=1;k<=depth;k++)
      if(iLow(Symbol(),tf,sh-k)<=v || iLow(Symbol(),tf,sh+k)<v) return(false);
   return(true);
}
bool GetTwoPivots(int tf,bool highs,double &latest,double &previous,int &latestShift)
{
   int found=0; latest=0; previous=0; latestShift=-1;
   for(int sh=PivotDepth+1;sh<ScanBars;sh++)
   {
      bool ok=highs?PivotHigh(tf,sh,PivotDepth):PivotLow(tf,sh,PivotDepth);
      if(!ok) continue;
      double p=highs?iHigh(Symbol(),tf,sh):iLow(Symbol(),tf,sh);
      if(found==0){latest=p;latestShift=sh;found++;}
      else {previous=p;found++;break;}
   }
   return(found>=2);
}
int StructureTrend(int tf)
{
   double h1,h2,l1,l2; int hs,ls;
   if(!GetTwoPivots(tf,true,h1,h2,hs) || !GetTwoPivots(tf,false,l1,l2,ls)) return(0);
   if(h1>h2 && l1>l2) return(1);
   if(h1<h2 && l1<l2) return(-1);
   return(0);
}
void DrawHLine(string name,double price,color clr,int style=STYLE_DOT)
{
   if(!DrawObjects) return;
   if(ObjectFind(0,name)<0) ObjectCreate(0,name,OBJ_HLINE,0,0,price);
   ObjectSetDouble(0,name,OBJPROP_PRICE1,price);
   ObjectSetInteger(0,name,OBJPROP_COLOR,clr);
   ObjectSetInteger(0,name,OBJPROP_STYLE,style);
}
void DrawMarker(string name,datetime when,double price,int arrowCode,color clr,string caption)
{
   if(!DrawObjects || when<=0 || price<=0) return;
   if(ObjectFind(0,name)<0) ObjectCreate(0,name,OBJ_ARROW,0,when,price);
   else ObjectMove(0,name,0,when,price);
   ObjectSetInteger(0,name,OBJPROP_ARROWCODE,arrowCode);
   ObjectSetInteger(0,name,OBJPROP_COLOR,clr);
   ObjectSetInteger(0,name,OBJPROP_WIDTH,2);
   string txt=name+"_TXT";
   if(ObjectFind(0,txt)<0) ObjectCreate(0,txt,OBJ_TEXT,0,when,price);
   else ObjectMove(0,txt,0,when,price);
   ObjectSetText(txt,caption,8,"Arial",clr);
}
void DrawDashboard()
{
   if(!DrawObjects) return;
   string name=PREFIX+"DASHBOARD";
   string trend=(StructureTrend(PERIOD_H4)==1?"BULLISH":
                 StructureTrend(PERIOD_H4)==-1?"BEARISH":"UNCONFIRMED");
   double hh,ph,ll,pl; int hs,ls;
   string pricing="N/A";
   if(GetTwoPivots(PERIOD_H4,true,hh,ph,hs) &&
      GetTwoPivots(PERIOD_H4,false,ll,pl,ls))
   {
      double mid=(hh+ll)/2.0;
      pricing=(iClose(Symbol(),PERIOD_H4,1)<mid?"DISCOUNT":
               iClose(Symbol(),PERIOD_H4,1)>mid?"PREMIUM":"MIDPOINT");
   }
   string buyState=(g_m15SetupReady[0] && g_m15SetupConsumed[0]?"SETUP TRADED - WAIT NEW SWEEP":
                    g_m15SetupReady[0]?"CHoCH + POI READY":
                    g_m15SweepPending[0]?"BUY SWEEP RECORDED":"WAITING");
   string sellState=(g_m15SetupReady[1] && g_m15SetupConsumed[1]?"SETUP TRADED - WAIT NEW SWEEP":
                     g_m15SetupReady[1]?"CHoCH + POI READY":
                     g_m15SweepPending[1]?"SELL SWEEP RECORDED":"WAITING");
   string trade="NO OPEN TRADE";
   for(int i=OrdersTotal()-1;i>=0;i--)
      if(OrderSelect(i,SELECT_BY_POS,MODE_TRADES))
         if(OrderSymbol()==Symbol() && OrderMagicNumber()==MagicNumber)
         {trade=(OrderType()==OP_BUY?"BUY OPEN":"SELL OPEN");break;}
   string panel="TRADING BIBLE | "+Symbol()+" | M1 EXECUTION\n"+
      "H4 STRUCTURE: "+trend+"\n"+
      "H4 PRICING: "+pricing+"\n"+
      "M15 BUY: "+buyState+"\n"+
      "M15 SELL: "+sellState+"\n"+
      "TRADE: "+trade+"\n"+
      "Sequence: Sweep -> later CHoCH -> POI -> M1 break/retest";
   if(ObjectFind(0,name)<0) ObjectCreate(0,name,OBJ_LABEL,0,0,0);
   ObjectSetInteger(0,name,OBJPROP_CORNER,CORNER_LEFT_UPPER);
   ObjectSetInteger(0,name,OBJPROP_XDISTANCE,10);
   ObjectSetInteger(0,name,OBJPROP_YDISTANCE,18);
   ObjectSetInteger(0,name,OBJPROP_COLOR,clrWhite);
   ObjectSetInteger(0,name,OBJPROP_FONTSIZE,9);
   ObjectSetString(0,name,OBJPROP_FONT,"Arial");
   ObjectSetString(0,name,OBJPROP_TEXT,panel);
}
void DrawZone(string name,double zlow,double zhigh,datetime ztime,bool valid,color clr)
{
   if(!DrawObjects || !valid || zhigh<=zlow) return;
   datetime t2=TimeCurrent()+PeriodSeconds(PERIOD_H4)*20;
   if(ObjectFind(0,name)<0) ObjectCreate(0,name,OBJ_RECTANGLE,0,ztime,zhigh,t2,zlow);
   else {ObjectMove(0,name,0,ztime,zhigh);ObjectMove(0,name,1,t2,zlow);}
   ObjectSetInteger(0,name,OBJPROP_COLOR,clr);
   ObjectSetInteger(0,name,OBJPROP_BACK,true);
   ObjectSetInteger(0,name,OBJPROP_WIDTH,1);
}
bool FindLastOpposingZone(int tf,int direction,int maxBars,
                          double &zlow,double &zhigh,datetime &ztime)
{
   zlow=0; zhigh=0; ztime=0;
   for(int sh=2;sh<=maxBars;sh++)
   {
      double o=iOpen(Symbol(),tf,sh), c=iClose(Symbol(),tf,sh);
      if((direction==1 && c<o) || (direction==-1 && c>o))
      {
         zlow=(direction==1?iLow(Symbol(),tf,sh):MathMin(o,c));
         zhigh=(direction==1?MathMax(o,c):iHigh(Symbol(),tf,sh));
         ztime=iTime(Symbol(),tf,sh);
         return(zhigh>zlow);
      }
   }
   return(false);
}
bool ZoneTouched(int tf,double zlow,double zhigh,bool valid,int fromShift,int toShift)
{
   if(!valid || zhigh<=zlow) return(false);
   for(int sh=fromShift;sh>=toShift;sh--)
      if(iLow(Symbol(),tf,sh)<=zhigh && iHigh(Symbol(),tf,sh)>=zlow) return(true);
   return(false);
}
bool LiquiditySweep(int tf,int direction,double &sweptLevel)
{
   // Mechanical interpretation: use the older of the two recent confirmed swing points
   // as the liquidity level. Return that exact level so the later CHoCH tests the
   // same price that was swept (rather than a different, newer pivot).
   sweptLevel=0;
   int count=0;
   for(int sh=3;sh<MathMin(ScanBars,45);sh++)
   {
      if(direction==1 && PivotLow(tf,sh,PivotDepth))
      { sweptLevel=iLow(Symbol(),tf,sh); count++; if(count==2) break; }
      if(direction==-1 && PivotHigh(tf,sh,PivotDepth))
      { sweptLevel=iHigh(Symbol(),tf,sh); count++; if(count==2) break; }
   }
   if(count<2 || sweptLevel<=0) return(false);
   double tol=2*Point;
   if(direction==1)
      return(iLow(Symbol(),tf,1)<sweptLevel-tol && iClose(Symbol(),tf,1)>sweptLevel);
   return(iHigh(Symbol(),tf,1)>sweptLevel+tol && iClose(Symbol(),tf,1)<sweptLevel);
}
void ResetM15State(int idx)
{
   g_m15SweepPending[idx]=false; g_m15SetupReady[idx]=false; g_m15SetupConsumed[idx]=false;
   g_m15SweepTime[idx]=0; g_m15ReadyTime[idx]=0; g_m15ChochLevel[idx]=0;
   g_m15ZoneLow[idx]=0; g_m15ZoneHigh[idx]=0; g_m15ZoneTime[idx]=0;
   g_m1BreakPending[idx]=false; g_m1BreakTime[idx]=0;
}
void ProcessM15Direction(int direction)
{
   int idx=(direction==1?0:1);
   double sh,ph,sl,pl; int hs,ls;
   if(!GetTwoPivots(PERIOD_M15,true,sh,ph,hs) ||
      !GetTwoPivots(PERIOD_M15,false,sl,pl,ls)){Diag(9);return;}
   Diag(8);
   datetime closedBarTime=iTime(Symbol(),PERIOD_M15,1);
   if(closedBarTime<=0) return;
   if(g_m15SweepPending[idx])
   {
      int age=iBarShift(Symbol(),PERIOD_M15,g_m15SweepTime[idx],true);
      if(age<0 || age>8){g_m15SweepPending[idx]=false;g_m15SweepTime[idx]=0;}
   }
   if(g_m15SetupReady[idx])
   {
      int readyAge=iBarShift(Symbol(),PERIOD_M15,g_m15ReadyTime[idx],true);
      if(readyAge<0 || readyAge>8) ResetM15State(idx);
      else return;
   }
   // Stage 1: record a sweep and the swing level to be broken.
   if(!g_m15SweepPending[idx])
   {
      double sweptLevel=0;
      if(LiquiditySweep(PERIOD_M15,direction,sweptLevel))
      {
         g_m15SweepPending[idx]=true;
         g_m15SweepTime[idx]=closedBarTime;
         g_m15ChochLevel[idx]=sweptLevel;
         Diag(10);
         double sweepPrice=(direction==1?iLow(Symbol(),PERIOD_M15,1):iHigh(Symbol(),PERIOD_M15,1));
         DrawMarker(PREFIX+(direction==1?"BUY_SWEEP_":"SELL_SWEEP_")+IntegerToString((int)closedBarTime),closedBarTime,sweepPrice,direction==1?233:234,direction==1?clrAqua:clrOrange,"LIQUIDITY SWEEP");
      }
      else Diag(11);
      return; // Same-candle sweep + CHoCH is not accepted.
   }
   // Stage 2: CHoCH must close beyond that level on a later M15 candle.
   if(closedBarTime<=g_m15SweepTime[idx]) return;
   bool choch=(direction==1?
      iClose(Symbol(),PERIOD_M15,1)>g_m15ChochLevel[idx]:
      iClose(Symbol(),PERIOD_M15,1)<g_m15ChochLevel[idx]);
   if(!choch){Diag(13);return;}
   Diag(12);
   double zl,zh; datetime zt;
   if(!FindLastOpposingZone(PERIOD_M15,direction,35,zl,zh,zt))
   {Diag(15);g_m15SweepPending[idx]=false;return;}
   Diag(14);
   g_m15ZoneLow[idx]=zl; g_m15ZoneHigh[idx]=zh; g_m15ZoneTime[idx]=zt;
   g_m15ReadyTime[idx]=closedBarTime; g_m15SetupReady[idx]=true;
   g_m15SweepPending[idx]=false;
   DrawZone(PREFIX+(direction==1?"M15_POI_BUY":"M15_POI_SELL"),
      zl,zh,zt,true,direction==1?clrDeepSkyBlue:clrTomato);
}
void UpdateM15StatesOnNewBar()
{
   datetime currentBar=iTime(Symbol(),PERIOD_M15,0);
   if(currentBar<=0 || currentBar==g_lastM15Bar) return;
   g_lastM15Bar=currentBar;
   ProcessM15Direction(1); ProcessM15Direction(-1);
}
bool M15Setup(int direction,double &zlow,double &zhigh,datetime &ztime)
{
   int idx=(direction==1?0:1);
   if(!g_m15SetupReady[idx] || g_m15SetupConsumed[idx])
   {
      g_m1BreakPending[idx]=false; g_m1BreakTime[idx]=0;
      return(false);
   }
   zlow=g_m15ZoneLow[idx]; zhigh=g_m15ZoneHigh[idx]; ztime=g_m15ZoneTime[idx];
   return(zhigh>zlow);
}


void LogM1RetestEvidence(int direction,double zlow,double zhigh)
{
   if(!EnableDiagnostics || !DetailedM1Diagnostics) return;
   int overlapCount=0;
   string overlaps="";
   double scanLow=DBL_MAX,scanHigh=-DBL_MAX;
   for(int sh=5;sh>=1;sh--)
   {
      double lo=iLow(Symbol(),PERIOD_M1,sh);
      double hi=iHigh(Symbol(),PERIOD_M1,sh);
      if(lo<scanLow) scanLow=lo;
      if(hi>scanHigh) scanHigh=hi;
      if(lo<=zhigh && hi>=zlow)
      {
         overlapCount++;
         overlaps=overlaps+" [shift="+IntegerToString(sh)+
            " time="+TimeToString(iTime(Symbol(),PERIOD_M1,sh),TIME_DATE|TIME_MINUTES)+
            " O="+DoubleToString(iOpen(Symbol(),PERIOD_M1,sh),Digits)+
            " H="+DoubleToString(hi,Digits)+
            " L="+DoubleToString(lo,Digits)+
            " C="+DoubleToString(iClose(Symbol(),PERIOD_M1,sh),Digits)+"]";
      }
   }
   int idx=(direction==1?0:1);
   Print("M1 RETEST DIAGNOSTIC | direction=",direction==1?"BUY":"SELL",
      " | M15_POI_time=",TimeToString(g_m15ZoneTime[idx],TIME_DATE|TIME_MINUTES),
      " | zoneLow=",DoubleToString(zlow,Digits),
      " | zoneHigh=",DoubleToString(zhigh,Digits),
      " | scanBars=5..1 | overlaps=",overlapCount,
      " | scannedLow=",DoubleToString(scanLow,Digits),
      " | scannedHigh=",DoubleToString(scanHigh,Digits),
      " | latestClosedBarTime=",TimeToString(iTime(Symbol(),PERIOD_M1,1),TIME_DATE|TIME_MINUTES),
      " | latestClosedLow=",DoubleToString(iLow(Symbol(),PERIOD_M1,1),Digits),
      " | latestClosedHigh=",DoubleToString(iHigh(Symbol(),PERIOD_M1,1),Digits),
      " | latestClosedOverlaps=",(iLow(Symbol(),PERIOD_M1,1)<=zhigh && iHigh(Symbol(),PERIOD_M1,1)>=zlow?"YES":"NO"),
      overlaps);
}

bool M1Confirm(int direction,double zlow,double zhigh,bool zoneValid,
                double &entry,double &stop,double &target)
{
   int idx=(direction==1?0:1);
   datetime closedM1Time=iTime(Symbol(),PERIOD_M1,1);
   if(closedM1Time<=0) return(false);

   // Stage 1: record a confirmed M1 structure break. The break candle
   // cannot also count as the later POI retest.
   if(!g_m1BreakPending[idx])
   {
      double sh,ph,sl,pl; int hs,ls;
      if(!GetTwoPivots(PERIOD_M1,true,sh,ph,hs) ||
         !GetTwoPivots(PERIOD_M1,false,sl,pl,ls))
      {Diag(17);return(false);}
      bool breakOK=(direction==1?iHigh(Symbol(),PERIOD_M1,1)>sh:
                                 iLow(Symbol(),PERIOD_M1,1)<sl);
      if(!breakOK){Diag(21);return(false);}
      Diag(20);
      g_m1BreakPending[idx]=true;
      g_m1BreakTime[idx]=closedM1Time;
      DrawMarker(PREFIX+"M1_BREAK_"+IntegerToString((int)closedM1Time),
         closedM1Time,direction==1?iHigh(Symbol(),PERIOD_M1,1):iLow(Symbol(),PERIOD_M1,1),
         direction==1?233:234,direction==1?clrLime:clrTomato,"M1 STRUCTURE BREAK");
      Print("M1 BREAK RECORDED | direction=",direction==1?"BUY":"SELL",
         " | breakTime=",TimeToString(closedM1Time,TIME_DATE|TIME_MINUTES),
         " | M15_POI_time=",TimeToString(g_m15ZoneTime[idx],TIME_DATE|TIME_MINUTES),
         " | zoneLow=",DoubleToString(zlow,Digits),
         " | zoneHigh=",DoubleToString(zhigh,Digits),
         " | waiting for a later closed M1 candle to retest");
      return(false);
   }

   // Stage 2: only a candle that closed strictly after the break may retest.
   if(closedM1Time<=g_m1BreakTime[idx]) return(false);
   bool retest=(iLow(Symbol(),PERIOD_M1,1)<=zhigh &&
                iHigh(Symbol(),PERIOD_M1,1)>=zlow);
   if(!retest)
   {
      Diag(23);
      if(EnableDiagnostics && DetailedM1Diagnostics)
         Print("M1 RETEST WAIT | direction=",direction==1?"BUY":"SELL",
            " | breakTime=",TimeToString(g_m1BreakTime[idx],TIME_DATE|TIME_MINUTES),
            " | candleTime=",TimeToString(closedM1Time,TIME_DATE|TIME_MINUTES),
            " | zoneLow=",DoubleToString(zlow,Digits),
            " | zoneHigh=",DoubleToString(zhigh,Digits),
            " | candleLow=",DoubleToString(iLow(Symbol(),PERIOD_M1,1),Digits),
            " | candleHigh=",DoubleToString(iHigh(Symbol(),PERIOD_M1,1),Digits));
      return(false);
   }

   Diag(22);
   Diag(24);
   LogM1RetestEvidence(direction,zlow,zhigh);
   DrawMarker(PREFIX+"M1_RETEST_"+IntegerToString((int)closedM1Time),
      closedM1Time,direction==1?iLow(Symbol(),PERIOD_M1,1):iHigh(Symbol(),PERIOD_M1,1),
      direction==1?233:234,clrGold,"M1 POI RETEST AFTER BREAK");
   Print("M1 SEQUENTIAL RETEST CONFIRMED | direction=",direction==1?"BUY":"SELL",
      " | breakTime=",TimeToString(g_m1BreakTime[idx],TIME_DATE|TIME_MINUTES),
      " | retestTime=",TimeToString(closedM1Time,TIME_DATE|TIME_MINUTES));

   entry=(direction==1?Ask:Bid);
   stop=(direction==1?zlow-StopBufferPoints*Point:
                       zhigh+StopBufferPoints*Point);
   double weakHigh,prevHigh,weakLow,prevLow; int a,b;
   if(direction==1)
   {
      if(!GetTwoPivots(PERIOD_M15,true,weakHigh,prevHigh,a)){Diag(27);return(false);}
      target=weakHigh;
      if(target<=entry || stop>=entry){Diag(27);return(false);}
   }
   else
   {
      if(!GetTwoPivots(PERIOD_M15,false,weakLow,prevLow,b)){Diag(27);return(false);}
      target=weakLow;
      if(target>=entry || stop<=entry){Diag(27);return(false);}
   }
   Diag(26);
   Diag(16);
   return(true);
}
bool BuildSignal(int direction,double &entry,double &sl,double &tp)
{
   if(StructureTrend(PERIOD_H4)!=direction){Diag(1);return(false);}
   Diag(0);
   double hh,ph,ll,pl; int hs,ls;
   if(!GetTwoPivots(PERIOD_H4,true,hh,ph,hs) ||
      !GetTwoPivots(PERIOD_H4,false,ll,pl,ls)){Diag(19);return(false);}
   Diag(18);
   double mid=(hh+ll)/2.0;
   double price=iClose(Symbol(),PERIOD_H4,1);
   if((direction==1 && price>=mid) || (direction==-1 && price<=mid)){Diag(3);return(false);}
   Diag(2);
   double h4low,h4high; datetime h4time;
   bool h4valid=FindLastOpposingZone(PERIOD_H4,direction,45,h4low,h4high,h4time);
   if(!h4valid){Diag(5);return(false);}
   Diag(4);
   if(!ZoneTouched(PERIOD_H4,h4low,h4high,h4valid,8,1)){Diag(7);return(false);}
   Diag(6);
   DrawZone(PREFIX+"H4_POI",h4low,h4high,h4time,h4valid,
            direction==1?clrDodgerBlue:clrIndianRed);
   DrawHLine(PREFIX+"H4_MID",mid,clrGold,STYLE_DASH);
   double m15low,m15high; datetime m15time;
   bool m15valid=M15Setup(direction,m15low,m15high,m15time);
   if(!m15valid) return(false);
   if(!M1Confirm(direction,m15low,m15high,m15valid,entry,sl,tp)) return(false);
   return(true);
}
void ManageOpenTrades()
{
   if(!EnableEURUSDManagement || StringFind(Symbol(),"EURUSD")<0) return;
   for(int i=OrdersTotal()-1;i>=0;i--)
   {
      if(!OrderSelect(i,SELECT_BY_POS,MODE_TRADES)) continue;
      if(OrderSymbol()!=Symbol() || OrderMagicNumber()!=MagicNumber) continue;
      if(OrderType()!=OP_BUY && OrderType()!=OP_SELL) continue;
      double risk=MathAbs(OrderOpenPrice()-OrderStopLoss());
      if(risk<=0) continue;
      double pips=risk/PipSize();
      if(pips<2.5)
      {
         double trigger=(OrderType()==OP_BUY?OrderOpenPrice()+4.0*risk:
                                              OrderOpenPrice()-4.0*risk);
         bool reached=(OrderType()==OP_BUY?Bid>=trigger:Ask<=trigger);
         string gv="TB_PC_"+IntegerToString(OrderTicket());
         if(reached && !GlobalVariableCheck(gv))
         {
            double closeLots=OrderLots()*PartialClosePercent/100.0;
            double minLot=MarketInfo(Symbol(),MODE_MINLOT);
            double step=MarketInfo(Symbol(),MODE_LOTSTEP);
            closeLots=MathFloor(closeLots/step)*step;
            if(closeLots>=minLot && closeLots<OrderLots())
            {
               if(OrderClose(OrderTicket(),closeLots,
                  OrderType()==OP_BUY?Bid:Ask,ManagementSlippage,clrViolet))
                  GlobalVariableSet(gv,1);
            }
         }
      }
      // >2.5 pips: break of first opposing 1M POI is not yet reliably
      // machine-defined by the book; therefore this version does not guess.
      // Exactly 2.5 pips is also explicitly left unmanaged.
   }
}

bool ValidateStops(int direction,double entry,double stop,double target,string &reason)
{
   double minDistance=MarketInfo(Symbol(),MODE_STOPLEVEL)*Point;
   RefreshRates();
   if(direction==1)
   {
      if(stop>=entry || target<=entry)
      { reason="BUY SL/TP on wrong side of entry"; return(false); }
      if((Bid-stop)<minDistance || (target-Bid)<minDistance)
      { reason="BUY SL/TP inside broker stop level"; return(false); }
   }
   else
   {
      if(stop<=entry || target>=entry)
      { reason="SELL SL/TP on wrong side of entry"; return(false); }
      if((stop-Ask)<minDistance || (Ask-target)<minDistance)
      { reason="SELL SL/TP inside broker stop level"; return(false); }
   }
   reason="";
   return(true);
}

void TryEntry()
{
   if(ManualNewsPause || HasPosition()) return;
   if(MaxSpreadPoints>0 && (Ask-Bid)/Point>MaxSpreadPoints) return;
   double e,s,t;
   int dirs[2]={1,-1};
   for(int k=0;k<2;k++)
   {
      int d=dirs[k];
      if((d==1 && !EnableLong) || (d==-1 && !EnableShort)) continue;
      if(!BuildSignal(d,e,s,t)) continue;
      datetime sig=iTime(Symbol(),PERIOD_M1,1);
      if(sig==g_lastSignal) return;
      double lots=Lots;
      double minLot=MarketInfo(Symbol(),MODE_MINLOT);
      double maxLot=MarketInfo(Symbol(),MODE_MAXLOT);
      double step=MarketInfo(Symbol(),MODE_LOTSTEP);
      lots=MathMax(minLot,MathMin(maxLot,MathFloor(lots/step)*step));
      RefreshRates();
      e=NormalizeDouble((d==1?Ask:Bid),Digits);
      s=NormalizeDouble(s,Digits); t=NormalizeDouble(t,Digits);
      string stopReason="";
      if(!ValidateStops(d,e,s,t,stopReason))
      {
         Print("TradingBible entry rejected before OrderSend. Direction=",d,
               " Reason=",stopReason," Entry=",DoubleToString(e,Digits),
               " SL=",DoubleToString(s,Digits)," TP=",DoubleToString(t,Digits),
               " StopLevelPoints=",MarketInfo(Symbol(),MODE_STOPLEVEL));
         return;
      }
      int type=(d==1?OP_BUY:OP_SELL);
      ResetLastError();
      int ticket=OrderSend(Symbol(),type,lots,e,SlippagePoints,s,t,
                           "TradingBible price-action",MagicNumber,0,
                           d==1?clrDodgerBlue:clrTomato);
      if(ticket>0)
      {
         g_lastSignal=sig;
         g_m15SetupConsumed[d==1?0:1]=true;
         g_m1BreakPending[d==1?0:1]=false;
         g_m1BreakTime[d==1?0:1]=0;
         DrawHLine(PREFIX+"ENTRY",e,clrAqua,STYLE_SOLID);
         DrawHLine(PREFIX+"SL",s,clrRed,STYLE_SOLID);
         DrawHLine(PREFIX+"TP",t,clrLime,STYLE_SOLID);
         Print("TradingBible order opened. Direction=",d," Entry=",e," SL=",s," TP=",t);
      }
      else
      {
         int err=GetLastError();
         Print("OrderSend failed. Error=",err,
               " Direction=",d," Entry=",DoubleToString(e,Digits),
               " SL=",DoubleToString(s,Digits)," TP=",DoubleToString(t,Digits),
               " StopLevelPoints=",MarketInfo(Symbol(),MODE_STOPLEVEL));
      }
      return;
   }
}
void OnDeinit(const int reason)
{
   PrintDiagSummary();
}
int OnInit()
{
   if(Period()!=PERIOD_M1)
      Print("NOTICE: Attach/run on M1. EA reads closed M1, M15 and H4 candles.");
   if(PivotDepth<1 || Lots<=0 || ScanBars<30) return(INIT_PARAMETERS_INCORRECT);
   ArrayInitialize(g_diag,0);
   ArrayInitialize(g_m15SweepPending,false);
   ArrayInitialize(g_m15SetupReady,false);
   ArrayInitialize(g_m15SetupConsumed,false);
   ArrayInitialize(g_m1BreakPending,false);
   ArrayInitialize(g_m1BreakTime,0);
   g_lastM15Bar=iTime(Symbol(),PERIOD_M15,0);
   Print("TradingBible EA initialized. Harmonic patterns: DISABLED. All automatic thresholds are documented software interpretations. Diagnostics=",EnableDiagnostics);
   return(INIT_SUCCEEDED);
}
void OnTick()
{
   ManageOpenTrades();
   UpdateM15StatesOnNewBar();
   if(NewM1Bar()) TryEntry();
}
//+------------------------------------------------------------------+
