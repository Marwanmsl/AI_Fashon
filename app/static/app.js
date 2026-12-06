let cart=JSON.parse(localStorage.getItem("fashionCart")||"[]");
const money=n=>"AED "+Number(n).toFixed(0);
async function loadProducts(){
 const q=encodeURIComponent(document.getElementById("search").value);
 const category=encodeURIComponent(document.getElementById("category").value);
 const gender=encodeURIComponent(document.getElementById("gender").value);
 const r=await fetch(`/api/products?q=${q}&category=${category}&gender=${gender}`);
 const data=await r.json();
 const cats=[...new Set(data.map(x=>x.category))];
 const select=document.getElementById("category");
 if(select.options.length===1) cats.forEach(c=>{let o=document.createElement("option");o.value=c;o.textContent=c;select.appendChild(o)});
 document.getElementById("products").innerHTML=data.map(p=>`
 <article class="product">
 <img src="${p.image}" alt="${p.name}">
 <div class="product-body"><div class="meta">${p.category} · ${p.color}</div><h3>${p.name}</h3>
 <div class="meta">${p.description}</div><div class="price">${money(p.price)}</div>
 <button class="add" onclick="addToCart(${p.id})">Add to cart</button></div></article>`).join("");
}
async function addToCart(id){
 const r=await fetch("/api/products/"+id); const p=await r.json();
 let x=cart.find(i=>i.id===id); if(x)x.quantity++; else cart.push({...p,quantity:1});
 saveCart(); toggleCart(true);
}
function saveCart(){localStorage.setItem("fashionCart",JSON.stringify(cart));renderCart()}
function renderCart(){
 document.getElementById("cartCount").textContent=cart.reduce((a,b)=>a+b.quantity,0);
 document.getElementById("cartItems").innerHTML=cart.length?cart.map(x=>`<div class="cart-row"><img src="${x.image}"><div><b>${x.name}</b><div>${money(x.price)} × ${x.quantity}</div><button onclick="removeCart(${x.id})">Remove</button></div></div>`).join(""):"<p>Your cart is empty.</p>";
 document.getElementById("cartTotal").textContent=money(cart.reduce((a,b)=>a+b.price*b.quantity,0));
}
function removeCart(id){cart=cart.filter(x=>x.id!==id);saveCart()}
function toggleCart(force){document.getElementById("cart").classList.toggle("open",force===true?!0:undefined)}
async function checkout(){
 if(!cart.length)return alert("Your cart is empty.");
 const total=cart.reduce((a,b)=>a+b.price*b.quantity,0);
 const r=await fetch("/api/orders",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({items:cart,total})});
 const d=await r.json(); if(!r.ok)return alert(d.detail||"Order failed");
 alert("Demo order #"+d.order_id+" created successfully.");
 cart=[];saveCart();toggleCart(false);
}
async function sendChat(){
 const input=document.getElementById("chatInput"), msg=input.value.trim(); if(!msg)return;
 const box=document.getElementById("messages"); box.innerHTML+=`<div class="user-msg">${escapeHtml(msg)}</div>`;
 input.value=""; box.innerHTML+=`<div id="typing" class="ai-msg">Thinking...</div>`;box.scrollTop=box.scrollHeight;
 const r=await fetch("/api/ai/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:msg})});
 const d=await r.json();document.getElementById("typing")?.remove();
 box.innerHTML+=`<div class="ai-msg">${escapeHtml(d.reply).replace(/\n/g,"<br>")}</div>`;box.scrollTop=box.scrollHeight;
}
function escapeHtml(s){return s.replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#039;"}[c]))}
loadProducts();renderCart();
