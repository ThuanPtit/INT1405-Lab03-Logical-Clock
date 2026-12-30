@echo off
chcp 65001 > nul
title LAB 3 - LOGICAL CLOCK SIMULATOR (LAMPORT + VECTOR CLOCK)
cd /d "%~dp0"
echo ====================================================================
echo   DANG CHAY MO PHONG LOGICAL CLOCK (3 TIEN TRINH P0, P1, P2)
echo ====================================================================
echo.
python logical_clock_simulator.py
echo.
echo ====================================================================
echo   DANG CHAY KICH BAN CO DINH (LUON CO XUNG DOT, CO ASSERT)
echo ====================================================================
echo.
python deterministic_scenario.py
echo.
echo ====================================================================
echo   HOAN TAT. NHAN PHIM BAT KY DE DONG CUA SO.
echo ====================================================================
pause > nul
