<?
$brokerageName = "<a rel='nofollow' target='_blank' href='https://qnt.co/interactive-brokers'>IB</a>";
$statusPageURL = "https://www.interactivebrokers.com/en/software/systemStatus.php";
include(DOCS_RESOURCES."/brokerages/security-and-stability.php");
?>

<h4>Connections</h4>
<p>By default, IB only supports one connection at a time to your account. If you interfere with your brokerage account while an algorithm is connected to it, the algorithm may stop executing. If you deploy a live running algorithm with your IB account and want to open Trader Workstation (TWS) with the same IB account, <a rel='nofollow' target="_blank" href='https://www.ibkrguides.com/clientportal/uar/addingusernamestoauser.htm'>create a second user on your IB account</a> and log in to TWS with the new user credentials. To run more than one algorithm with IB, <a rel="nofollow" target="_blank" href="https://www.interactivebrokers.com.hk/en/software/ptgstl/topics/ptgsubaccounts.htm">open an IB subaccount</a> for each additional algorithm.</p>

<p>If you can't log in to TWS with your credentials, contact IB. If you can log in to TWS but can't log in to the deployment wizard, <a href='/contact'>contact us</a> and provide the algorithm ID and deployment ID.</p>

<h4>SMS 2FA</h4>
<p>Our IB integration doesn't support Two-Factor Authentication (2FA) via SMS, the Online Security Code Card, or third-party authenticator apps (e.g., Microsoft Authenticator and Google Authenticator). Use the <a rel="nofollow" target="_blank" href="https://ibkrguides.com/securelogin/sls/ibkrmobile.htm">IB Key Security via IBKR Mobile</a> instead.</p>

<h4>Passkeys</h4>
<p>Our IB Gateway integration doesn't support passkey login, and we don't plan to add it. If IB requires a passkey in your jurisdiction, use the <a href='/docs/v2/cloud-platform/live-trading/brokerages/interactive-brokers#03-FIX-Integration'>IB FIX integration</a> or <a href='/docs/v2/cloud-platform/live-trading/brokerages'>another brokerage</a>.</p>

<h4>IP Restrictions</h4>
<p>If you have <a rel='nofollow' target="_blank" href='https://www.ibkrguides.com/brokerportal/usersettings/iprestrictions.htm'>IP restrictions</a> enabled on your IB account, ensure to whitelist our IP address 207.182.16.137.</p>