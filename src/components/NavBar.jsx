import React, { useState, useEffect, useRef } from "react";
import { Menu, X, ChevronDown, ClipboardCopy } from "lucide-react";
import { Link } from "react-router-dom";
import { HashLink } from "react-router-hash-link";
import { getAddress } from "ethers";

export default function NavBar() {
  const [isOpen, setIsOpen] = useState(false);
  const [account, setAccount] = useState(null);
  const [isConnecting, setIsConnecting] = useState(false);
  const [showDD, setShowDD] = useState(false); // wallet dropdown
  const [openMenu, setOpenMenu] = useState(null); // nav dropdown (About Us)
  const ddRef = useRef(null);

  const navItems = [
    { name: "Features", to: "/#features", type: "hash" },
    { name: "Tokenomics", to: "/#tokenomics", type: "hash" },
    { name: "Roadmap", to: "/#roadmap", type: "hash" },
    { name: "Team", to: "/#team", type: "hash" },
    { name: "FAQ", to: "/#faq", type: "hash" },
    {
      name: "About Us",
      to: "/about-us",
      type: "route",
      subItems: [
        { name: "Whitepaper", to: "/whitepaper", type: "route" },
        { name: "Legal Policies", to: "/legalpolicies", type: "route" },
        { name: "Partner", to: "/partner", type: "route" },
      ],
    },
  ];

  const shorten = (addr) => addr?.slice(0, 6) + "..." + addr?.slice(-4);

  const connectWallet = async () => {
    if (!window?.ethereum) {
      alert("MetaMask not detected.");
      return;
    }

    try {
      setIsConnecting(true);
      const accounts = await window.ethereum.request({
        method: "eth_requestAccounts",
      });
      const addr = getAddress(accounts[0]);
      setAccount(addr);
      localStorage.setItem("owlvest_connected", addr);
    } catch (err) {
      console.error(err);
    } finally {
      setIsConnecting(false);
    }
  };

  const disconnectWallet = async () => {
    try {
      if (window?.ethereum && account) {
        try {
          await window.ethereum.request({
            method: "wallet_revokePermissions",
            params: [{ eth_accounts: {} }],
          });
        } catch (_) {}
      }
      localStorage.clear();
      sessionStorage.clear();
      document.cookie.split(";").forEach((c) => {
        const [key] = c.split("=");
        document.cookie = `${key.trim()}=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/`;
      });

      setAccount(null);
      setShowDD(false);
    } catch (err) {
      console.error("Failed to disconnect:", err);
    }
  };

  const copyAddress = async () => {
    try {
      await navigator.clipboard.writeText(account);
      alert("Address copied!");
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    const restore = async () => {
      if (!window?.ethereum) return;
      const cached = localStorage.getItem("owlvest_connected");
      const authorised = await window.ethereum.request({
        method: "eth_accounts",
      });

      if (cached && authorised.includes(cached)) {
        setAccount(cached);
      } else if (authorised.length) {
        const addr = getAddress(authorised[0]);
        setAccount(addr);
        localStorage.setItem("owlvest_connected", addr);
      }
    };
    restore();
  }, []);

  useEffect(() => {
    if (!window?.ethereum) return;

    const handleAccountsChanged = (accounts) => {
      if (accounts.length) {
        const addr = getAddress(accounts[0]);
        setAccount(addr);
        localStorage.setItem("owlvest_connected", addr);
      } else {
        disconnectWallet();
      }
    };

    window.ethereum.on("accountsChanged", handleAccountsChanged);
    return () =>
      window.ethereum.removeListener("accountsChanged", handleAccountsChanged);
  }, []);

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (ddRef.current && !ddRef.current.contains(e.target)) setShowDD(false);
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () =>
      document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const AddressBadge = () => (
    <div className="relative inline-flex items-center space-x-2" ref={ddRef}>
      <span
        title={account}
        className="font-mono text-[#00F08F] bg-[#1B0E3F] px-3 py-1 rounded-lg shadow-inner select-none"
      >
        {shorten(account)}
      </span>
      <button
        onClick={copyAddress}
        className="text-gray-300 hover:text-white transition"
      >
        <ClipboardCopy size={18} className="cursor-pointer" />
      </button>
      <button
        onClick={() => setShowDD(!showDD)}
        className="text-gray-300 hover:text-white transition"
      >
        <ChevronDown size={18} className="cursor-pointer" />
      </button>
      {showDD && (
        <div className="absolute right-0 mt-2 w-32 bg-[#1B0E3F] border border-[#2F1C55] rounded-lg shadow-lg z-50">
          <button
            onClick={disconnectWallet}
            className="w-full text-left px-4 py-2 text-sm hover:bg-[#2F1C55]"
          >
            Disconnect
          </button>
        </div>
      )}
    </div>
  );

  return (
    <nav className="w-full bg-gradient-to-r from-[#1F1A31] via-[#2A1842] to-[#46166C] text-white shadow-md fixed top-8 z-40">
      <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between">
        <div className="text-xl font-bold tracking-wide text-white">
          <Link to="/">Owlvest</Link>
        </div>

        {/* Desktop Menu */}
        <ul className="hidden md:flex space-x-6 text-sm font-medium">
          {navItems.map((item, idx) => (
            <li key={idx} className="relative group">
              {item.type === "hash" ? (
                <HashLink
                  smooth
                  to={item.to}
                  className="hover:text-green-400 flex items-center"
                >
                  {item.name}
                </HashLink>
              ) : (
                <Link
                  to={item.to}
                  className="hover:text-green-400 flex items-center"
                >
                  {item.name}
                  {item.subItems && <ChevronDown size={14} className="ml-1" />}
                </Link>
              )}

              {/* Submenu */}
              {item.subItems && (
                <ul className="absolute left-0 mt-2 hidden group-hover:block bg-[#1B0E3F] text-white rounded-lg shadow-lg w-44">
                  {item.subItems.map((sub, subIdx) => (
                    <li key={subIdx}>
                      <Link
                        to={sub.to}
                        className="block px-4 py-2 hover:bg-[#2F1C55]"
                      >
                        {sub.name}
                      </Link>
                    </li>
                  ))}
                </ul>
              )}
            </li>
          ))}
        </ul>

        {/* Wallet */}
        <div className="hidden md:flex flex-col items-end ml-4 text-right">
          {account ? (
            <>
              <span className="text-xs text-gray-300 mb-1 -ml-4">
                Connected Wallet:
              </span>
              <AddressBadge />
            </>
          ) : (
            <button
              onClick={connectWallet}
              disabled={isConnecting}
              className="py-2 px-4 rounded-lg bg-[#00F08F] hover:bg-[#00e87e] text-black font-semibold transition disabled:opacity-50 shadow-lg"
            >
              {isConnecting ? "Connecting…" : "Connect Wallet"}
            </button>
          )}
        </div>

        {/* Mobile Toggle */}
        <div className="md:hidden">
          <button onClick={() => setIsOpen(!isOpen)}>
            {isOpen ? <X size={24} /> : <Menu size={24} />}
          </button>
        </div>
      </div>

      {/* Mobile Menu */}
      {isOpen && (
        <div className="md:hidden px-6 pb-4 bg-[#2A1842] space-y-3">
          {navItems.map((item, idx) => (
            <div key={idx}>
              {item.subItems ? (
                <>
                  <button
                    className="flex justify-between w-full text-left text-sm hover:text-green-400"
                    onClick={() => setOpenMenu(openMenu === idx ? null : idx)}
                  >
                    {item.name} <ChevronDown size={16} />
                  </button>
                  {openMenu === idx && (
                    <ul className="ml-4 mt-2 space-y-2">
                      {item.subItems.map((sub, subIdx) => (
                        <li key={subIdx}>
                          <Link
                            to={sub.to}
                            className="block text-sm hover:text-green-400"
                            onClick={() => setIsOpen(false)}
                          >
                            {sub.name}
                          </Link>
                        </li>
                      ))}
                    </ul>
                  )}
                </>
              ) : item.type === "hash" ? (
                <HashLink
                  smooth
                  to={item.to}
                  className="block text-sm hover:text-green-400"
                  onClick={() => setIsOpen(false)}
                >
                  {item.name}
                </HashLink>
              ) : (
                <Link
                  to={item.to}
                  className="block text-sm hover:text-green-400"
                  onClick={() => setIsOpen(false)}
                >
                  {item.name}
                </Link>
              )}
            </div>
          ))}

          {/* Wallet (Mobile) */}
          <div className="pt-4">
            {account ? (
              <div className="text-left space-y-1">
                <span className="text-xs text-gray-300 -ml-3">
                  Connected Wallet:
                </span>
                <AddressBadge />
              </div>
            ) : (
              <button
                onClick={connectWallet}
                disabled={isConnecting}
                className="w-full py-2 px-4 rounded-lg bg-[#00F08F] hover:bg-[#00e87e] text-black font-semibold transition disabled:opacity-50 shadow-lg"
              >
                {isConnecting ? "Connecting…" : "Connect Wallet"}
              </button>
            )}
          </div>
        </div>
      )}
    </nav>
  );
}
