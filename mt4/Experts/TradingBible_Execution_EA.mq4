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

datetime g_lastM1=0;
datetime g_lastSignal=0;
string   PREFIX="TB_";

struct Zone { double low; double high; datetime time; bool valid; };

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
void DrawZone(string name,Zone &z,color clr)
{
   if(!DrawObjects || !z.valid) return;
   datetime t2=TimeCurrent()+PeriodSeconds(PERIOD_H4)*20;
   if(ObjectFind(0,name)<0) ObjectCreate(0,name,OBJ_RECTANGLE,0,z.time,z.high,t2,z.low);
   else {ObjectMove(0,name,0,z.time,z.high);ObjectMove(0,name,1,t2,z.low);}
   ObjectSetInteger(0,name,OBJPROP_COLOR,clr);
   ObjectSetInteger(0,name,OBJPROP_BACK,true);
   ObjectSetInteger(0,name,OBJPROP_WIDTH,1);
}
Zone FindLastOpposingZone(int tf,int direction,int maxBars)
{
   Zone z; z.valid=false; z.low=0; z.high=0; z.time=0;
   // Last candle opposing the BOS direction, before the current closed impulse.
   for(int sh=2;sh<=maxBars;sh++)
   {
      double o=iOpen(Symbol(),tf,sh), c=iClose(Symbol(),tf,sh);
      if((direction==1 && c<o) || (direction==-1 && c>o))
      {
         z.low=(direction==1?iLow(Symbol(),tf,sh):MathMin(o,c));
         z.high=(direction==1?MathMax(o,c):iHigh(Symbol(),tf,sh));
         z.time=iTime(Symbol(),tf,sh); z.valid=(z.high>z.low); return(z);
      }
   }
   return(z);
}
bool ZoneTouched(int tf,Zone &z,int fromShift,int toShift)
{
   if(!z.valid) return(false);
   for(int sh=fromShift;sh>=toShift;sh--)
      if(iLow(Symbol(),tf,sh)<=z.high && iHigh(Symbol(),tf,sh)>=z.low) return(true);
   return(false);
}
bool LiquiditySweep(int tf,int direction)
{
   // Mechanical interpretation: sweep recent equal/clustered swing level and close back inside.
   double level=0; int count=0;
   for(int sh=3;sh<MathMin(ScanBars,45);sh++)
   {
      if(direction==1 && PivotLow(tf,sh,PivotDepth))
      { level=iLow(Symbol(),tf,sh); count++; if(count==2) break; }
      if(direction==-1 && PivotHigh(tf,sh,PivotDepth))
      { level=iHigh(Symbol(),tf,sh); count++; if(count==2) break; }
   }
   if(count<2 || level<=0) return(false);
   double tol=2*Point;
   if(direction==1)
      return(iLow(Symbol(),tf,1)<level-tol && iClose(Symbol(),tf,1)>level);
   return(iHigh(Symbol(),tf,1)>level+tol && iClose(Symbol(),tf,1)<level);
}
bool M15Setup(int direction,Zone &causal)
{
   double sh,ph,sl,pl; int hs,ls;
   if(!GetTwoPivots(PERIOD_M15,true,sh,ph,hs) ||
      !GetTwoPivots(PERIOD_M15,false,sl,pl,ls)) return(false);
   if(!LiquiditySweep(PERIOD_M15,direction)) return(false);
   // CHoCH: closed M15 candle body breaks the opposing confirmed swing.
   bool choch=(direction==1?iClose(Symbol(),PERIOD_M15,1)>sh:
                              iClose(Symbol(),PERIOD_M15,1)<sl);
   if(!choch) return(false);
   causal=FindLastOpposingZone(PERIOD_M15,direction,35);
   if(!causal.valid) return(false);
   DrawZone(PREFIX+"M15_POI",causal,direction==1?clrDeepSkyBlue:clrTomato);
   return(true);
}
bool M1Confirm(int direction,Zone &causal,double &entry,double &stop,double &target)
{
   double sh,ph,sl,pl; int hs,ls;
   if(!GetTwoPivots(PERIOD_M1,true,sh,ph,hs) ||
      !GetTwoPivots(PERIOD_M1,false,sl,pl,ls)) return(false);
   // Execution CHoCH: wick break on M1 is permitted by the book.
   bool breakOK=(direction==1?iHigh(Symbol(),PERIOD_M1,1)>sh:
                              iLow(Symbol(),PERIOD_M1,1)<sl);
   if(!breakOK || !ZoneTouched(PERIOD_M1,causal,5,1)) return(false);
   // Retest/flip proxy: closed candle trades back into the causal POI after the break.
   if(iLow(Symbol(),PERIOD_M1,1)>causal.high || iHigh(Symbol(),PERIOD_M1,1)<causal.low)
      return(false);
   entry=(direction==1?Ask:Bid);
   stop=(direction==1?causal.low-StopBufferPoints*Point:
                       causal.high+StopBufferPoints*Point);
   double weakHigh,prevHigh,weakLow,prevLow; int a,b;
   if(direction==1)
   {
      if(!GetTwoPivots(PERIOD_M15,true,weakHigh,prevHigh,a)) return(false);
      target=weakHigh;
      if(target<=entry || stop>=entry) return(false);
   }
   else
   {
      if(!GetTwoPivots(PERIOD_M15,false,weakLow,prevLow,b)) return(false);
      target=weakLow;
      if(target>=entry || stop<=entry) return(false);
   }
   return(true);
}
bool BuildSignal(int direction,double &entry,double &sl,double &tp)
{
   if(StructureTrend(PERIOD_H4)!=direction) return(false);
   double hh,ph,ll,pl; int hs,ls;
   if(!GetTwoPivots(PERIOD_H4,true,hh,ph,hs) ||
      !GetTwoPivots(PERIOD_H4,false,ll,pl,ls)) return(false);
   double mid=(hh+ll)/2.0;
   double price=iClose(Symbol(),PERIOD_H4,1);
   if(direction==1 && price>=mid) return(false); // buy discount
   if(direction==-1 && price<=mid) return(false); // sell premium
   Zone h4=FindLastOpposingZone(PERIOD_H4,direction,45);
   if(!h4.valid || !ZoneTouched(PERIOD_H4,h4,8,1)) return(false);
   DrawZone(PREFIX+"H4_POI",h4,direction==1?clrDodgerBlue:clrIndianRed);
   DrawHLine(PREFIX+"H4_MID",mid,clrGold,STYLE_DASH);
   Zone m15;
   if(!M15Setup(direction,m15)) return(false);
   if(!M1Confirm(direction,m15,entry,sl,tp)) return(false);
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
      e=NormalizeDouble(e,Digits); s=NormalizeDouble(s,Digits); t=NormalizeDouble(t,Digits);
      int type=(d==1?OP_BUY:OP_SELL);
      int ticket=OrderSend(Symbol(),type,lots,e,SlippagePoints,s,t,
                           "TradingBible price-action",MagicNumber,0,
                           d==1?clrDodgerBlue:clrTomato);
      if(ticket>0)
      {
         g_lastSignal=sig;
         DrawHLine(PREFIX+"ENTRY",e,clrAqua,STYLE_SOLID);
         DrawHLine(PREFIX+"SL",s,clrRed,STYLE_SOLID);
         DrawHLine(PREFIX+"TP",t,clrLime,STYLE_SOLID);
         Print("TradingBible order opened. Direction=",d," Entry=",e," SL=",s," TP=",t);
      }
      else Print("OrderSend failed. Error=",GetLastError());
      return;
   }
}
int OnInit()
{
   if(Period()!=PERIOD_M1)
      Print("NOTICE: Attach/run on M1. EA reads closed M1, M15 and H4 candles.");
   if(PivotDepth<1 || Lots<=0 || ScanBars<30) return(INIT_PARAMETERS_INCORRECT);
   Print("TradingBible EA initialized. Harmonic patterns: DISABLED. All automatic thresholds are documented software interpretations.");
   return(INIT_SUCCEEDED);
}
void OnTick()
{
   ManageOpenTrades();
   if(NewM1Bar()) TryEntry();
}
//+------------------------------------------------------------------+
