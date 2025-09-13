@echo off

REM 检查Python是否已安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
echo 错误: 未找到Python。请先安装Python 3.6或更高版本。
echo 安装完成后，请确保将Python添加到系统环境变量中。
pause
exit /b 1
)

REM 安装依赖
pip install -r requirements.txt
if %errorlevel% neq 0 (
echo 警告: 依赖安装可能不完整，请检查错误信息。
)

REM 运行爬虫脚本
python university_safety_crawler.py

REM 等待用户按任意键退出
if %errorlevel% neq 0 (
echo 爬虫运行过程中出现错误，请查看crawler.log获取详细信息。
) else (
echo 爬虫运行完成！结果已保存在regulations_data目录中。
)
pause