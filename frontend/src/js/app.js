import { api } from "./api.js";
import { LiveCamera } from "./camera.js";

const $ = (selector) => document.querySelector(selector);
const elements = {
  apiStatus: $("#api-status"), video: $("#camera-video"), placeholder: $("#camera-placeholder"),
  cameraState: $("#camera-state"), startCamera: $("#start-camera"), stopCamera: $("#stop-camera"),
  recognitionMessage: $("#recognition-message"), recognizedName: $("#recognized-name"),
  recognizedDetail: $("#recognized-detail"), addRecognized: $("#add-recognized"),
  productForm: $("#product-form"), productName: $("#product-name"),
  productCategory: $("#product-category"), productPrice: $("#product-price"),
  productList: $("#product-list"), productCount: $("#product-count"), cartList: $("#cart-list"),
  cartTotal: $("#cart-total"), clearCart: $("#clear-cart"),
};

let camera = null;
let recognitionReady = false;
let products = [];
let cart = [];

function setMessage(message, warning = true) {
  elements.recognitionMessage.textContent = message;
  elements.recognitionMessage.style.borderColor = warning ? "rgba(243,189,100,.25)" : "rgba(67,214,160,.25)";
  elements.recognitionMessage.style.color = warning ? "#f6d49b" : "#9debd0";
}

function money(value) {
  return Number(value).toFixed(2);
}

async function loadProducts() {
  products = await api.products();
  renderProducts();
}

function renderProducts() {
  elements.productCount.textContent = String(products.length);
  if (!products.length) {
    elements.productList.innerHTML = '<p class="muted">لا توجد منتجات مسجلة بعد.</p>';
    return;
  }
  elements.productList.replaceChildren(...products.map((product) => {
    const row = document.createElement("div");
    row.className = "product-row";
    const name = document.createElement("div");
    const strong = document.createElement("strong");
    strong.textContent = product.name;
    const small = document.createElement("small");
    small.textContent = product.category || `رقم المنتج ${product.id}`;
    name.append(strong, small);
    const price = document.createElement("span");
    price.className = "product-price";
    price.textContent = money(product.price);
    row.append(name, price);
    return row;
  }));
}

function renderCart() {
  elements.clearCart.disabled = cart.length === 0;
  if (!cart.length) {
    elements.cartList.innerHTML = '<p class="muted">السلة فارغة.</p>';
  } else {
    elements.cartList.replaceChildren(...cart.map((item) => {
      const row = document.createElement("div");
      row.className = "product-row";
      const label = document.createElement("strong");
      label.textContent = `${item.name} × ${item.quantity}`;
      const price = document.createElement("span");
      price.className = "product-price";
      price.textContent = money(Number(item.price) * item.quantity);
      row.append(label, price);
      return row;
    }));
  }
  const total = cart.reduce((sum, item) => sum + Number(item.price) * item.quantity, 0);
  elements.cartTotal.textContent = money(total);
}

function addProductToCart(product) {
  const existing = cart.find((item) => item.id === product.id);
  if (existing) existing.quantity += 1;
  else cart.push({ ...product, quantity: 1 });
  renderCart();
}

async function checkApi() {
  try {
    await api.health();
    elements.apiStatus.textContent = "الخادم متصل";
    elements.apiStatus.style.color = "#9debd0";
    const status = await api.recognitionStatus();
    recognitionReady = status.ready;
    if (!recognitionReady) setMessage("الكاميرا جاهزة للعرض، لكن نموذج التعرّف لم يُربط بعد. لن تظهر أسماء منتجات فعلية حتى دمج النموذج.");
    await loadProducts();
  } catch (error) {
    elements.apiStatus.textContent = "الخادم غير متصل";
    setMessage(`تعذر الاتصال بـ API: ${error.message}`);
  }
}

async function handleFrame(blob) {
  try {
    const result = await api.predictFrame(blob);
    if (result.status === "recognized" && result.candidates?.length) {
      const best = result.candidates[0];
      elements.recognizedName.textContent = best.product_name;
      elements.recognizedDetail.textContent = `درجة التشابه: ${(best.similarity * 100).toFixed(1)}%`;
      const product = products.find((item) => item.id === best.product_id);
      elements.addRecognized.disabled = !product;
      elements.addRecognized.onclick = () => product && addProductToCart(product);
    }
  } catch (error) {
    if (error.status === 503) {
      camera?.stopSampling();
      setMessage("وصل إطار الكاميرا إلى API، لكن نموذج التعرّف غير جاهز بعد.");
    } else {
      setMessage(`تعذر تحليل إطار الكاميرا: ${error.message}`);
    }
  }
}

async function startCamera() {
  try {
    camera = new LiveCamera(elements.video, handleFrame, (error) => setMessage(error.message));
    await camera.start();
    elements.video.style.display = "block";
    elements.placeholder.style.display = "none";
    elements.startCamera.disabled = true;
    elements.stopCamera.disabled = false;
    elements.cameraState.textContent = "الكاميرا تعمل";
    elements.cameraState.style.color = "#9debd0";
    setMessage(recognitionReady ? "الكاميرا تعمل. يتم تحليل إطارات مؤقتة من البث." : "الكاميرا تعمل للمعاينة. التعرف الفعلي ينتظر ربط النموذج.");
    if (recognitionReady) camera.startSampling();
  } catch (error) {
    setMessage(`لم نتمكن من تشغيل الكاميرا: ${error.message}`);
  }
}

function stopCamera() {
  camera?.stop();
  camera = null;
  elements.video.style.display = "none";
  elements.placeholder.style.display = "flex";
  elements.startCamera.disabled = false;
  elements.stopCamera.disabled = true;
  elements.cameraState.textContent = "متوقف";
  elements.cameraState.style.color = "";
}

elements.startCamera.addEventListener("click", startCamera);
elements.stopCamera.addEventListener("click", stopCamera);
elements.clearCart.addEventListener("click", () => { cart = []; renderCart(); });

elements.productForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const product = {
    name: elements.productName.value.trim(),
    category: elements.productCategory.value.trim() || null,
    price: Number(elements.productPrice.value),
  };
  try {
    await api.createProduct(product);
    elements.productForm.reset();
    await loadProducts();
    setMessage("تم حفظ بيانات المنتج في قاعدة البيانات المحلية.", false);
  } catch (error) {
    setMessage(`تعذر حفظ المنتج: ${error.message}`);
  }
});

window.addEventListener("beforeunload", stopCamera);
renderCart();
checkApi();
