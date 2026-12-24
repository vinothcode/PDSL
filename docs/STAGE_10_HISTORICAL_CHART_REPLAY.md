# Stage 10 — Historical Chart Visualization and Trade Replay

## Purpose
Display real historical OHLC candles with manually identified Trading Bible events so each trade can be visually audited across 4H, 15M and 1M.

## Inputs
1. Three separate candle CSV uploads: one each for 4H, 15M and 1M, each with timestamp, open, high, low, close. Each chart is plotted against its matching timeframe candles.
2. Annotation CSV: trade_id, timeframe, timestamp, annotation_type, price, zone_low, zone_high, zone_start, zone_end, direction, label, notes.

## Supported annotation types
BOS, CHoCH, flip, liquidity_sweep, inducement, supply_zone, demand_zone, POI, entry, stop_loss, target, management_event, protected_high, protected_low, targeted_high, targeted_low, structure_level, premium_discount_midpoint.

Zones use zone_low/zone_high and optional zone_start/zone_end. Point events use timestamp and price. Annotations can be filtered by trade_id.

## Visual outputs
Separate 4H, 15M and 1M candlestick charts, POI/supply/demand rectangles, event markers, and entry/SL/target/management labels. The filtered annotation table can be downloaded.

## Limitations
The current interface accepts one candle CSV per replay session and plots that same candle series in each timeframe chart. For accurate multi-timeframe replay, upload candles in the desired timeframe and select the corresponding chart; this initial version does not resample OHLC or synchronize multiple source files. It does not detect or validate chart events, calculate fills, or infer outcomes. All annotations are user supplied. A management event is a visual note only and is not evidence that the event was correctly triggered.
