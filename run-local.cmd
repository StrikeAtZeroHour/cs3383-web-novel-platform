@echo off
REM Convenience wrapper for double-clicking in Explorer.
REM Runs start-server.cmd in the same folder with port 8000.
call "%~dp0start-server.cmd" %*
