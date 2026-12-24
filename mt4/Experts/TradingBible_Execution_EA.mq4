// Trading Bible EA scaffold
// No trading logic is enabled. The source-book rules must first be implemented
// and validated in Python, then ported with parity tests.
#property strict
int OnInit()
{
   Print("Trading Bible EA scaffold loaded. Trading disabled: source rules are not yet implemented and validated.");
   return(INIT_SUCCEEDED);
}
void OnTick()
{
   // Intentionally no orders. Do not add inferred strategy logic here.
}
