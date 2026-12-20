#define UNICODE
#include <windows.h>
static WCHAR path[32768],app[32768],cmd[]=L"pythonw.exe -B main.py";
int WINAPI WinMain(HINSTANCE instance,HINSTANCE prev,LPSTR args,int show){
    DWORD n=GetModuleFileNameW(NULL,path,32768);
    while(n && path[n-1]!=L'\\') n--;
    path[n]=0;
    lstrcpyW(app,path);
    lstrcatW(app,L"runtime\\pythonw.exe");
    STARTUPINFOW si={0};
    PROCESS_INFORMATION pi={0};
    si.cb=sizeof(si);
    if(!CreateProcessW(app,cmd,NULL,NULL,FALSE,0,NULL,path,&si,&pi)){
        MessageBoxW(NULL,L"Extract the entire ZIP first. Then run Play.bat for diagnostics.",L"Pixel Christmas",MB_OK);
        ExitProcess(1);
    }
    WaitForSingleObject(pi.hProcess,INFINITE);
    DWORD rc=1;
    GetExitCodeProcess(pi.hProcess,&rc);
    if(rc)MessageBoxW(NULL,L"Please run Play.bat to see the error.",L"Pixel Christmas",MB_OK);
    ExitProcess(rc);
}
